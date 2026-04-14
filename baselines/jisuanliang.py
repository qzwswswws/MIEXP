import torch
from torch import nn
from thop import profile
from conformer_copy import Conformer  # 请确保模型文件在相同目录
from thop.profile import register_hooks



def calculate_parameters(model):
    """计算模型参数量"""
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    
    # 分层统计
    layer_params = {}
    for name, module in model.named_modules():
        if isinstance(module, nn.Module) and not isinstance(module, nn.ModuleList):
            params = sum(p.numel() for p in module.parameters())
            if params > 0:
                layer_params[name] = params
    
    return total_params, trainable_params, layer_params

def calculate_flops(model, input_shape):
    """计算模型计算量(FLOPs)"""
    input_tensor = torch.randn(input_shape)
    
    # 添加异常捕获机制
    try:
        flops, _ = profile(
            model, 
            inputs=(input_tensor,)
        )
    except AttributeError as e:
        raise RuntimeError("FLOPs计算失败，请检查模型结构兼容性") from e
    
    return flops

def calculate_mac(model, input_shape):
    """计算模型访存量(MAC)"""
    # 使用PyTorch Profiler获取内存统计
    with torch.profiler.profile(
        profile_memory=True,
        record_shapes=True,
        with_flops=True
    ) as prof:
        input_tensor = torch.randn(input_shape)
        _ = model(input_tensor)
    
    # 解析profiler结果
    mem_stats = prof.key_averages().table(sort_by="self_cpu_memory_usage", row_limit=100)
    
    # 计算总访存量
    total_mac = 0
    for event in prof.key_averages():
        total_mac += event.cpu_memory_usage 
    
    return total_mac, mem_stats

def main():
    # 初始化模型
    model = Conformer(emb_size=40, depth=6, n_classes=4, window_size=8)
    input_shape = (1, 1, 22, 1000)  # (batch, channel, height, width)
    
    # 计算参数量
    total_params, trainable_params, layer_params = calculate_parameters(model)
    
    # 计算FLOPs
    flops = calculate_flops(model, input_shape)
    
    # 计算访存量
    mac, mem_profile = calculate_mac(model, input_shape)
    
    # 打印结果
    print("="*50)
    print(f"输入形状: {input_shape}")
    print(f"总参数量: {total_params/1e6:.2f}M")
    print(f"可训练参数: {trainable_params/1e6:.2f}M")
    print(f"计算量(FLOPs): {flops/1e9:.2f}G")
    print(f"访存量(MAC): {mac/1e9:.2f}GB")
    
    print("\n分层参数量统计:")
    for name, params in layer_params.items():
        print(f"{name.ljust(30)}: {params/1e6:.2f}M")
    
    print("\n内存分析报告:")
    print(mem_profile)

if __name__ == "__main__":
    main()
