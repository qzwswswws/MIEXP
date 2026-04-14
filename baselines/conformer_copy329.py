"""
EEG Conformer 

Convolutional Transformer for EEG decoding

Couple CNN and Transformer in a concise manner with amazing results
"""
# remember to change paths

import argparse
import os
from sklearn.metrics import confusion_matrix
gpus = [0]
os.environ['CUDA_DEVICE_ORDER'] = 'PCI_BUS_ID'
os.environ["CUDA_VISIBLE_DEVICES"] = ','.join(map(str, gpus))
import numpy as np
import math
import glob
import random
import itertools
import datetime
import time
import datetime
import sys
import scipy.io

import torchvision.transforms as transforms
from torchvision.utils import save_image, make_grid

from torch.utils.data import DataLoader
from torch.autograd import Variable
from torchsummary import summary
import torch.autograd as autograd
from torchvision.models import vgg19

import torch.nn as nn
import torch.nn.functional as F
import torch
import torch.nn.init as init

from torch.utils.data import Dataset
from PIL import Image
import torchvision.transforms as transforms
from sklearn.decomposition import PCA

import torch
import torch.nn.functional as F
import matplotlib.pyplot as plt

from torch import nn
from torch import Tensor
from PIL import Image
from torchvision.transforms import Compose, Resize, ToTensor
from einops import rearrange, reduce, repeat
from einops.layers.torch import Rearrange, Reduce
# from common_spatial_pattern import csp

import matplotlib.pyplot as plt
# from torch.utils.tensorboard import SummaryWriter
from torch.backends import cudnn
cudnn.benchmark = False
cudnn.deterministic = True
from torch.utils.tensorboard import SummaryWriter
import os
os.environ["CUDA_LAUNCH_BLOCKING"] = "1"

# writer = SummaryWriter('./TensorBoardX/')


# Convolution module
# use conv to capture local features, instead of postion embedding.
class PatchEmbedding(nn.Module):
    def __init__(self, emb_size=40):
        # self.patch_size = patch_size
        super().__init__()

        self.shallownet = nn.Sequential(
            nn.Conv2d(1, 40, (1, 25), (1, 1)),#b,40,22,976
            nn.Conv2d(40, 40, (22, 1), (1, 1)),#b,40,1,976
            nn.BatchNorm2d(40),
            nn.ELU(),
            nn.AvgPool2d((1, 75), (1, 20)),  # b,40,1,61 pooling acts as slicing to obtain 'patch' along the time dimension as in ViT
            nn.Dropout(0.5),
        )

        self.projection = nn.Sequential(
            nn.Conv2d(40, 40, (1, 1), stride=(1, 1)),  # transpose, conv could enhance fiting ability slightly
            Rearrange('b e (h) (w) -> b (h w) e'),#b,61,40
        )


    def forward(self, x: Tensor) -> Tensor:
        b, _, _, _ = x.shape
        x = self.shallownet(x)
        x = self.projection(x)
        return x


class MultiHeadAttention(nn.Module):
    def __init__(self, emb_size, num_heads, dropout):
        super().__init__()
        self.emb_size = emb_size
        self.num_heads = num_heads
        self.keys = nn.Linear(emb_size, emb_size)
        self.queries = nn.Linear(emb_size, emb_size)
        self.values = nn.Linear(emb_size, emb_size)
        self.att_drop = nn.Dropout(dropout)
        self.projection = nn.Linear(emb_size, emb_size)

    def forward(self, x: Tensor, mask: Tensor = None) -> Tensor:
        queries = rearrange(self.queries(x), "b n (h d) -> b h n d", h=self.num_heads)#b，5，61，8
        keys = rearrange(self.keys(x), "b n (h d) -> b h n d", h=self.num_heads)
        values = rearrange(self.values(x), "b n (h d) -> b h n d", h=self.num_heads)
        energy = torch.einsum('bhqd, bhkd -> bhqk', queries, keys)  #b ,5,61,61
        if mask is not None:
            fill_value = torch.finfo(torch.float32).min 
            energy.mask_fill(~mask, fill_value)

        scaling = self.emb_size ** (1 / 2)
        att = F.softmax(energy / scaling, dim=-1)
        att = self.att_drop(att)
        out = torch.einsum('bhal, bhlv -> bhav ', att, values)#b,5,61,8
        out = rearrange(out, "b h n d -> b n (h d)")#b,61,40
        out = self.projection(out)
        return out

class OptimizedLocalAttention(nn.Module):
    def __init__(self, emb_size, num_heads, dropout, window_size=15):
        super().__init__()
        assert emb_size % num_heads == 0, "emb_size must be divisible by num_heads"
        self.emb_size = emb_size
        self.num_heads = num_heads
        self.head_dim = emb_size // num_heads
        self.window_size = window_size
        self.dropout = dropout

        self.qkv = nn.Linear(emb_size, emb_size * 3)
        self.proj = nn.Linear(emb_size, emb_size)
        self.attn_drop = nn.Dropout(dropout)



    def forward(self, x: Tensor) -> Tensor:
        B, N, C = x.shape
        pad_left = self.window_size // 2
        pad_right = (self.window_size - 1) // 2

        qkv = self.qkv(x).reshape(B, N, 3, self.num_heads, self.head_dim).permute(2, 0, 3, 1, 4)
        q, k, v = qkv[0], qkv[1], qkv[2]  # [B, h, N, d]

        # 调整填充方式
        k = torch.nn.functional.pad(k, (0, 0, pad_left, pad_right), value=0)  # [B, h, N+pad, d]
        v = torch.nn.functional.pad(v, (0, 0, pad_left, pad_right), value=0)

        k_windows = k.unfold(2, self.window_size, 1)  # [B, h, N, d, W]
        v_windows = v.unfold(2, self.window_size, 1)  # [B, h, N, d, W]

        k_windows = k_windows.permute(0, 1, 2, 4, 3)  # [B, h, N, W, d]
        q = q.unsqueeze(3)  # [B, h, N, 1, d]

        attn = (q @ k_windows.transpose(-1, -2)).squeeze(3)  # [B, h, N, W]


        attn = attn.softmax(dim=-1)
        attn = self.attn_drop(attn)

        out = (attn.unsqueeze(3) @ v_windows.permute(0, 1, 2, 4, 3)).squeeze(3)
        out = out.transpose(1, 2).reshape(B, N, C)
        return self.proj(out)


class LocalAttention(nn.Module):
    def __init__(self, emb_size, num_heads, dropout, window_size):
        super().__init__()
        self.emb_size = emb_size
        self.num_heads = num_heads
        self.window_size = window_size
        self.keys = nn.Linear(emb_size, emb_size)
        self.queries = nn.Linear(emb_size, emb_size)
        self.values = nn.Linear(emb_size, emb_size)
        self.att_drop = nn.Dropout(dropout)
        self.projection = nn.Linear(emb_size, emb_size)

    def forward(self, x: Tensor, mask: Tensor = None) -> Tensor:
        queries = rearrange(self.queries(x), "b n (h d) -> b h n d", h=self.num_heads)
        keys = rearrange(self.keys(x), "b n (h d) -> b h n d", h=self.num_heads)
        values = rearrange(self.values(x), "b n (h d) -> b h n d", h=self.num_heads)
        
        # 创建局部注意力掩码，限制只关注窗口内的时间点
        b, h, n, d = queries.shape
        local_mask = torch.ones(n, n, device=x.device)
        for i in range(n):
            local_mask[i, max(0, i-self.window_size):min(n, i+self.window_size+1)] = 0
        local_mask = local_mask.bool().unsqueeze(0).unsqueeze(0)
        
        energy = torch.einsum('bhqd, bhkd -> bhqk', queries, keys)
        energy.masked_fill_(local_mask, torch.finfo(torch.float32).min)
        
        scaling = self.emb_size ** (1/2)
        att = F.softmax(energy / scaling, dim=-1)
        att = self.att_drop(att)
        out = torch.einsum('bhal, bhlv -> bhav ', att, values)
        out = rearrange(out, "b h n d -> b n (h d)")
        out = self.projection(out)
        return out



class ResidualAdd(nn.Module):
    def __init__(self, fn):
        super().__init__()
        self.fn = fn

    def forward(self, x, **kwargs):
        res = x
        x = self.fn(x, **kwargs)
        x += res
        return x


class FeedForwardBlock(nn.Sequential):
    def __init__(self, emb_size, expansion, drop_p):
        super().__init__(
            nn.Linear(emb_size, expansion * emb_size),
            nn.GELU(),
            nn.Dropout(drop_p),
            nn.Linear(expansion * emb_size, emb_size),
        )


class GELU(nn.Module):
    def forward(self, input: Tensor) -> Tensor:
        return input*0.5*(1.0+torch.erf(input/math.sqrt(2.0)))

class Permute(nn.Module):
    def __init__(self, a,b,c):
        super().__init__()
        self.a = a
        self.b=b
        self.c =c
        
    def forward(self, x):
        return x.permute(self.a,self.b,self.c)



class TransformerEncoderBlock(nn.Sequential):
    def __init__(self,
                 emb_size,
                 window_size,
                 num_heads=5,
                 drop_p=0.5,
                 forward_expansion=4,
                 forward_drop_p=0.5,
                 ):
        super().__init__(
            ResidualAdd(nn.Sequential(
                nn.LayerNorm(40),#0全部是时间layer，1全部是特征nl
                LocalAttention(emb_size, num_heads, drop_p, window_size),#b,40,61
                nn.Dropout(drop_p)
            )),
            ResidualAdd(nn.Sequential(
                nn.LayerNorm(40),#这里选择61，为保证提取特征在时间上的先后大小关系，至于不同特征
                FeedForwardBlock(
                    emb_size, expansion=forward_expansion, drop_p=forward_drop_p),
                nn.Dropout(drop_p)
            )
            ))


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument('--window_size', type=int, required=True)
    return parser.parse_args()

class TransformerEncoder(nn.Sequential):
    def __init__(self, depth, emb_size, window_size):
        super().__init__(*[TransformerEncoderBlock(emb_size,window_size) for _ in range(depth)])

class HierarchicalTransformerEncoder(nn.Module):
    def __init__(self, depth, emb_size):
        super().__init__()
        self.layers = nn.ModuleList([TransformerEncoderBlock(emb_size) for _ in range(depth)])
        self.fusion = nn.Sequential(
            nn.Linear(emb_size * depth, emb_size),
            nn.ReLU(),
            nn.Dropout(0.1)
        )
        
    def forward(self, x):
        outputs = []
        for layer in self.layers:
            x = layer(x)
            outputs.append(x)
        
        # 融合所有层的输出
        concat_features = torch.cat(outputs, dim=-1)
        fused_features = self.fusion(concat_features)
        
        return fused_features


class ClassificationHead(nn.Sequential):
    def __init__(self, emb_size, n_classes):
        super().__init__()
        
        # global average pooling
        self.clshead = nn.Sequential(
            Reduce('b n e -> b n', reduction='mean'),# b,40,这里改了
            nn.LayerNorm(40),
            nn.Linear(emb_size, n_classes)
        )
        self.fc = nn.Sequential(
            nn.Linear(1840, 256),
            nn.ELU(),
            nn.Dropout(0.5),
            nn.Linear(256, 32),
            nn.ELU(),
            nn.Dropout(0.3),
            nn.Linear(32, 4)
        )

    def forward(self, x):
        x = x.contiguous().view(x.size(0), -1)
        out = self.fc(x)
        return x, out

class Conformer(nn.Sequential):
    def __init__(self, emb_size=40, depth=6, n_classes=4, window_size=8, **kwargs):
            super().__init__(
                PatchEmbedding(emb_size),
                TransformerEncoder(depth, emb_size, window_size),  # 需要修改TransformerEncoder
                ClassificationHead(emb_size, n_classes)
            )


class ExP():
    def __init__(self, nsub, window_size):
        super(ExP, self).__init__()
        self.batch_size = 72
        self.n_epochs = 450
        self.c_dim = 4
        self.lr = 0.0002
        self.b1 = 0.5
        self.b2 = 0.999
        self.dimension = (190, 50)
        self.nSub = nsub

        self.start_epoch = 0
        self.root = os.environ.get("BCI2A_DATA_ROOT", "/home/woqiu/下载/standard_2a_data/")

        self.log_write = open("./results/log_subject%d.txt" % self.nSub, "w")


        self.Tensor = torch.cuda.FloatTensor
        self.LongTensor = torch.cuda.LongTensor

        self.criterion_l1 = torch.nn.L1Loss().cuda()
        self.criterion_l2 = torch.nn.MSELoss().cuda()
        self.criterion_cls = torch.nn.CrossEntropyLoss().cuda()

        self.model = Conformer(window_size=window_size).cuda()
        #self.model = nn.DataParallel(self.model, device_ids=[i for i in range(len(gpus))])
        self.model = self.model.cuda()
        # summary(self.model, (1, 22, 1000))
        # 创建各种记录目录
        self.experiment_name = f"subject_{self.nSub}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.log_dir = f"./logsSh.{window_size}/{self.experiment_name}"
        self.model_dir = f"./models/{self.experiment_name}"
        self.result_dir = f"./results/{self.experiment_name}"
        
        os.makedirs(self.log_dir, exist_ok=True)
        os.makedirs(self.model_dir, exist_ok=True)
        os.makedirs(self.result_dir, exist_ok=True)
        
        # 详细日志记录初始化
        self.train_log_path = f"{self.log_dir}/train_log.csv"
        self.test_log_path = f"{self.log_dir}/test_log.csv"
        self.epoch_log_path = f"{self.log_dir}/epoch_log.csv"
        
        # 初始化CSV日志文件
        with open(self.train_log_path, 'w') as f:
            f.write("epoch,batch,loss,accuracy,lr,time\n")
        with open(self.test_log_path, 'w') as f:
            f.write("epoch,loss,accuracy,time\n")
        with open(self.epoch_log_path, 'w') as f:
            f.write("epoch,train_loss,train_acc,test_loss,test_acc,epoch_time,total_time\n")
        
        # 初始化TensorBoard
        self.writer = SummaryWriter(log_dir=self.log_dir)


    # Segmentation and Reconstruction (S&R) data augmentation
    def interaug(self, timg, label):  
        aug_data = []
        aug_label = []
        for cls4aug in range(4):
            cls_idx = np.where(label == cls4aug + 1)
            tmp_data = timg[cls_idx]
            tmp_label = label[cls_idx]

            tmp_aug_data = np.zeros((int(self.batch_size / 4), 1, 22, 1000))
            for ri in range(int(self.batch_size / 4)):
                for rj in range(8):
                    rand_idx = np.random.randint(0, tmp_data.shape[0], 8)
                    tmp_aug_data[ri, :, :, rj * 125:(rj + 1) * 125] = tmp_data[rand_idx[rj], :, :,
                                                                      rj * 125:(rj + 1) * 125]

            aug_data.append(tmp_aug_data)
            aug_label.append(tmp_label[:int(self.batch_size / 4)])
        aug_data = np.concatenate(aug_data)
        aug_label = np.concatenate(aug_label)
        aug_shuffle = np.random.permutation(len(aug_data))
        aug_data = aug_data[aug_shuffle, :, :]
        aug_label = aug_label[aug_shuffle]

        aug_data = torch.from_numpy(aug_data).cuda()
        aug_data = aug_data.float()
        aug_label = torch.from_numpy(aug_label-1).cuda()
        aug_label = aug_label.long()
        return aug_data, aug_label

    def get_source_data(self):
        # ! please please recheck if you need validation set 
        # ! and the data segement compared methods used

        # train data
        self.total_data = scipy.io.loadmat(self.root + 'A0%dT.mat' % self.nSub)
        self.train_data = self.total_data['data']
        self.train_label = self.total_data['label']

        self.train_data = np.transpose(self.train_data, (2, 1, 0))
        self.train_data = np.expand_dims(self.train_data, axis=1)
        self.train_label = np.transpose(self.train_label)

        self.allData = self.train_data
        self.allLabel = self.train_label[0]

        shuffle_num = np.random.permutation(len(self.allData))
        self.allData = self.allData[shuffle_num, :, :, :]
        self.allLabel = self.allLabel[shuffle_num]

        # test data
        self.test_tmp = scipy.io.loadmat(self.root + 'A0%dE.mat' % self.nSub)
        self.test_data = self.test_tmp['data']
        self.test_label = self.test_tmp['label']

        self.test_data = np.transpose(self.test_data, (2, 1, 0))
        self.test_data = np.expand_dims(self.test_data, axis=1)
        self.test_label = np.transpose(self.test_label)

        self.testData = self.test_data
        self.testLabel = self.test_label[0]


        # standardize
        target_mean = np.mean(self.allData)
        target_std = np.std(self.allData)
        self.allData = (self.allData - target_mean) / target_std
        self.testData = (self.testData - target_mean) / target_std

        # data shape: (trial, conv channel, electrode channel, time samples)
        return self.allData, self.allLabel, self.testData, self.testLabel


    def train(self):

        img, label, test_data, test_label = self.get_source_data()

        img = torch.from_numpy(img)
        label = torch.from_numpy(label - 1)

        dataset = torch.utils.data.TensorDataset(img, label)
        self.dataloader = torch.utils.data.DataLoader(dataset=dataset, batch_size=self.batch_size, shuffle=True)

        test_data = torch.from_numpy(test_data)
        test_label = torch.from_numpy(test_label - 1)
        test_dataset = torch.utils.data.TensorDataset(test_data, test_label)
        self.test_dataloader = torch.utils.data.DataLoader(dataset=test_dataset, batch_size=self.batch_size, shuffle=True)

        # Optimizers
        self.optimizer = torch.optim.Adam(self.model.parameters(), lr=self.lr, betas=(self.b1, self.b2))

        test_data = Variable(test_data.type(self.Tensor))
        test_label = Variable(test_label.type(self.LongTensor))

        bestAcc = 0
        averAcc = 0
        num = 0
        Y_true = 0
        Y_pred = 0

        # Train the cnn model
        total_step = len(self.dataloader)
        curr_lr = self.lr
        start_time = time.time()
        for e in range(self.n_epochs):
            # in_epoch = time.time()
            epoch_start_time = time.time()
            self.model.train()
            # 记录每个batch的损失和准确率
            batch_losses = []
            batch_accs = []
            for i, (img, label) in enumerate(self.dataloader):

                img = Variable(img.cuda().type(self.Tensor))
                label = Variable(label.cuda().type(self.LongTensor))

                # data augmentation
                aug_data, aug_label = self.interaug(self.allData, self.allLabel)
                img = torch.cat((img, aug_data))
                label = torch.cat((label, aug_label))


                tok, outputs = self.model(img)

                loss = self.criterion_cls(outputs, label) 

                self.optimizer.zero_grad()
                loss.backward()
                self.optimizer.step()
                 # 记录batch信息
                with open(self.train_log_path, 'a') as f:
                    f.write(f"{e},{i},{loss},{self.lr}\n")
                
                # 写入TensorBoard
                global_step = e * total_step + i
                self.writer.add_scalar('Train/Loss_Batch', loss, global_step)


            # out_epoch = time.time()


            # test process
            if (e + 1) % 1 == 0:
                self.model.eval()
                Tok, Cls = self.model(test_data)


                test_loss = self.criterion_cls(Cls, test_label)
                y_pred = torch.max(Cls, 1)[1]
                test_acc = float((y_pred == test_label).cpu().numpy().astype(int).sum()) / float(test_label.size(0))
                train_pred = torch.max(outputs, 1)[1]
                train_acc = float((train_pred == label).cpu().numpy().astype(int).sum()) / float(label.size(0))

                # 记录测试信息
                with open(self.test_log_path, 'a') as f:
                    f.write(f"{e},{test_loss},{test_acc},{time.time()-epoch_start_time}\n")
                
                # 写入TensorBoard
                self.writer.add_scalar('Train/Loss_Epoch', loss, e)
                self.writer.add_scalar('Train/Accuracy_Epoch', train_acc, e)
                self.writer.add_scalar('Test/Loss', test_loss, e)
                self.writer.add_scalar('Test/Accuracy', test_acc, e)
                
                # 保存最佳模型
                if test_acc > bestAcc:
                    bestAcc = test_acc
                    torch.save(self.model.state_dict(), f"{self.model_dir}/best_model.pth")
                    # 保存混淆矩阵数据
                    conf_matrix = confusion_matrix(test_label.cpu().numpy(), y_pred.cpu().numpy())
                    np.save(f"{self.result_dir}/best_confusion_matrix.npy", conf_matrix)

                print('Epoch:', e,
                      '  Train loss: %.6f' % loss.detach().cpu().numpy(),
                      '  Test loss: %.6f' % test_loss.detach().cpu().numpy(),
                      '  Train accuracy %.6f' % train_acc,
                      '  Test accuracy is %.6f' % test_acc)

                self.log_write.write(str(e) + "    " + str(test_acc) + "\n")
                num = num + 1
                averAcc = averAcc + test_acc
                if test_acc > bestAcc:
                    bestAcc = test_acc
                    Y_true = test_label
                    Y_pred = y_pred

        # # 将模型转换为 TorchScript
        # scripted_model = torch.jit.script(self.model)

        # # 保存 TorchScript /
        # torch.jit.save(scripted_model, 'scripted_model.pt')
        #torch.save(self.model, 'modelfor%d.pt' % self.nSub)
        averAcc = averAcc / num
        print('The average accuracy is:', averAcc)
        print('The best accuracy is:', bestAcc)
        self.log_write.write('The average accuracy is: ' + str(averAcc) + "\n")
        self.log_write.write('The best accuracy is: ' + str(bestAcc) + "\n")

        return bestAcc, averAcc, Y_true, Y_pred
        # writer.close()


def main():    
    args = parse_args()
    for attempt in range(5):
        try:
            best = 0
            aver = 0
            result_write = open("./results/sub_result.txt", "w")

            # 创建总结果文件
            summary_file = "./results/all_subjects_results.csv"
            with open(summary_file, 'w') as f:
                f.write("subject,seed,best_accuracy,average_accuracy,convergence_epoch,max_train_test_gap,training_time\n")

            for i in range(9):
                starttime = datetime.datetime.now()


                seed_n = np.random.randint(2025)
                print('seed is ' + str(seed_n))
                random.seed(seed_n)
                np.random.seed(seed_n)
                torch.manual_seed(seed_n)
                torch.cuda.manual_seed(seed_n)
                torch.cuda.manual_seed_all(seed_n)


                print('Subject %d' % (i+1))
                exp = ExP(i + 1,args.window_size)

                bestAcc, averAcc, Y_true, Y_pred = exp.train()
                print('THE BEST ACCURACY IS ' + str(bestAcc))
                result_write.write('Subject ' + str(i + 1) + ' : ' + 'Seed is: ' + str(seed_n) + "\n")
                result_write.write('Subject ' + str(i + 1) + ' : ' + 'The best accuracy is: ' + str(bestAcc) + "\n")
                result_write.write('Subject ' + str(i + 1) + ' : ' + 'The average accuracy is: ' + str(averAcc) + "\n")

                endtime = datetime.datetime.now()
                print('subject %d duration: '%(i+1) + str(endtime - starttime))
                best = best + bestAcc
                aver = aver + averAcc
                # if i == 0:
                #     yt = Y_true
                #     yp = Y_pred
                # else:
                #     yt = torch.cat((yt, Y_true))
                #     yp = torch.cat((yp, Y_pred))


            best = best #/ 9
            aver = aver #/ 9

            result_write.write('**The average Best accuracy is: ' + str(best) + "\n")
            result_write.write('The average Aver accuracy is: ' + str(aver) + "\n")
            result_write.close()
            break
        except Exception as e:
            print(f"尝试 {attempt+1}/{5} 失败，错误: {str(e)}")
            if attempt == 4:  # max_retries=5, 最后一次尝试失败则退出
                sys.exit(1)

if __name__ == "__main__":
    print(time.asctime(time.localtime(time.time())))
    main()
    print(time.asctime(time.localtime(time.time())))
