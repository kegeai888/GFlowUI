import yaml
import torch
import os

# 配置文件读取
def load_config(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        config = yaml.safe_load(f)
    return config

# 显卡性能检测
def get_gpu_info():
    """获取GPU信息"""
    if not torch.cuda.is_available():
        return {
            'name': 'CPU',
            'memory_gb': 0,
            'memory_mb': 0,
            'gpu_count': 0,
            'recommendation': '使用CPU模式，处理速度较慢但功能正常'
        }

    gpu_count = torch.cuda.device_count()
    current_gpu = torch.cuda.current_device()
    props = torch.cuda.get_device_properties(current_gpu)
    memory_gb = props.total_memory / 1024**3

    return {
        'name': props.name,
        'memory_gb': memory_gb,
        'memory_mb': props.total_memory,
        'gpu_count': gpu_count,
        'current_gpu': current_gpu,
        'recommendation': f'检测到 {props.name} ({memory_gb:.1f}GB显存)，推荐使用高质量处理模式'
    }

# 根据显卡性能和分辨率推荐配置
def get_recommended_config(resolution, gpu_info=None, mode='video'):
    """
    根据分辨率和GPU性能推荐配置

    Args:
        resolution (int): 目标分辨率
        gpu_info (dict): GPU信息，如果为None则自动检测
        mode (str): 'video' 或 'image'

    Returns:
        dict: 推荐的配置值和建议信息
    """
    if gpu_info is None:
        gpu_info = get_gpu_info()

    # 根据分辨率计算复杂度
    complexity_map = {
        480: 1.0,    # 低复杂度
        720: 2.0,    # 中低复杂度
        1080: 3.5,   # 中等复杂度
        1440: 5.0,   # 高复杂度
        2160: 8.0    # 极高复杂度
    }

    complexity = complexity_map.get(resolution, 3.5)

    # 根据GPU显存和模式推荐批处理大小
    gpu_memory_gb = gpu_info['memory_gb']

    if mode == 'video':
        recommendations = {
            # (分辨率, 显存GB): (批处理大小, 帧率, 建议信息)
            (480, 0): (5, 24, "CPU模式：小分辨率适合快速预览，批处理大小适中"),
            (480, 4): (8, 30, "入门级GPU：小分辨率可使用较大批处理，追求处理速度"),
            (480, 8): (10, 30, "主流GPU：小分辨率推荐最大批处理，最高效率"),
            (480, 16): (10, 60, "高端GPU：小分辨率可使用最高帧率，流畅体验"),

            (720, 0): (3, 24, "CPU模式：中等分辨率需要较小批处理，平衡性能"),
            (720, 4): (5, 25, "入门级GPU：中等分辨率推荐中等批处理"),
            (720, 8): (8, 30, "主流GPU：中等分辨率推荐较大批处理，良好速度"),
            (720, 16): (10, 30, "高端GPU：中等分辨率推荐大批处理，高效处理"),

            (1080, 0): (1, 24, "CPU模式：高分辨率仅支持单帧处理，处理较慢"),
            (1080, 4): (3, 25, "入门级GPU：高分辨率推荐小批处理，平衡质量和速度"),
            (1080, 8): (5, 25, "主流GPU：高分辨率推荐中等批处理，良好效果"),
            (1080, 16): (8, 30, "高端GPU：高分辨率推荐大批处理，高质量输出"),

            (1440, 0): (1, 24, "CPU模式：超高分辨率仅支持单帧处理，时间较长"),
            (1440, 4): (2, 24, "入门级GPU：超高分辨率推荐极小批处理"),
            (1440, 8): (4, 25, "主流GPU：超高分辨率推荐小批处理"),
            (1440, 16): (6, 25, "高端GPU：超高分辨率推荐中等批处理"),

            (2160, 0): (1, 24, "CPU模式：4K分辨率仅支持单帧处理，处理时间很长"),
            (2160, 4): (1, 24, "入门级GPU：4K分辨率仅支持单帧处理"),
            (2160, 8): (2, 24, "主流GPU：4K分辨率推荐小批处理"),
            (2160, 16): (4, 24, "高端GPU：4K分辨率推荐小批处理")
        }
    else:  # image mode
        recommendations = {
            (480, 0): (1, "CPU模式：小分辨率处理快速，单张处理稳定"),
            (480, 4): (1, "入门级GPU：小分辨率推荐单张处理，确保质量"),
            (480, 8): (1, "主流GPU：小分辨率推荐单张处理，最佳质量"),
            (480, 16): (1, "高端GPU：小分辨率推荐单张处理，完美质量"),

            (720, 0): (1, "CPU模式：中等分辨率需要更多处理时间，建议单张"),
            (720, 4): (1, "入门级GPU：中等分辨率推荐单张处理，保证质量"),
            (720, 8): (1, "主流GPU：中等分辨率推荐单张处理，高质量输出"),
            (720, 16): (1, "高端GPU：中等分辨率推荐单张处理，极致质量"),

            (1080, 0): (1, "CPU模式：高分辨率处理较慢，建议单张处理"),
            (1080, 4): (1, "入门级GPU：高分辨率推荐单张处理，确保稳定"),
            (1080, 8): (1, "主流GPU：高分辨率推荐单张处理，高质量输出"),
            (1080, 16): (1, "高端GPU：高分辨率推荐单张处理，完美效果"),

            (1440, 0): (1, "CPU模式：超高分辨率处理时间长，建议单张"),
            (1440, 4): (1, "入门级GPU：超高分辨率仅支持单张处理"),
            (1440, 8): (1, "主流GPU：超高分辨率推荐单张处理"),
            (1440, 16): (1, "高端GPU：超高分辨率推荐单张处理"),

            (2160, 0): (1, "CPU模式：4K分辨率处理时间极长，请耐心等待"),
            (2160, 4): (1, "入门级GPU：4K分辨率仅支持单张处理"),
            (2160, 8): (1, "主流GPU：4K分辨率推荐单张处理"),
            (2160, 16): (1, "高端GPU：4K分辨率推荐单张处理")
        }

    key = (resolution, min(int(gpu_memory_gb), 16))  # 限制最大16GB显存评估
    default_key = (resolution, 0)  # CPU模式默认

    # 查找推荐配置
    if key in recommendations:
        batch_info, additional_info = recommendations[key], ""
        if mode == 'video':
            batch_size, frame_rate, info = batch_info
            return {
                'batch_size': batch_size,
                'frame_rate': frame_rate,
                'info': info,
                'gpu_info': gpu_info['recommendation'],
                'complexity': complexity
            }
        else:
            batch_size, info = batch_info
            return {
                'batch_size': batch_size,
                'info': info,
                'gpu_info': gpu_info['recommendation'],
                'complexity': complexity
            }

    # 使用默认配置
    if mode == 'video':
        batch_size, frame_rate, info = recommendations.get(default_key, (1, 24, "使用默认配置"))
        return {
            'batch_size': batch_size,
            'frame_rate': frame_rate,
            'info': info,
            'gpu_info': gpu_info['recommendation'],
            'complexity': complexity
        }
    else:
        batch_size, info = recommendations.get(default_key, (1, "使用默认配置"))
        return {
            'batch_size': batch_size,
            'info': info,
            'gpu_info': gpu_info['recommendation'],
            'complexity': complexity
        }