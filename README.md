# GFlowUI

基于ComfyUI API的专业AI图像和视频超分辨率处理工具，专注于图片放大和视频超分辨率放大技术。

## 🎯 功能特性

- 🖼️ **图片放大**: 基于SeedVR2技术的图片超分辨率放大
- 🎬 **视频放大**: 基于SeedVR2的视频超分辨率放大技术
- 🖥️ **简洁界面**: 单Tab设计，所有功能一目了然
- 🔧 **参数控制**: 完整的处理参数控制（分辨率、批处理大小、帧率等）
- 💾 **自动保存**: 处理结果自动保存到outputs目录
- 🚀 **高性能**: 支持CUDA加速，GPU推理优化
- 📊 **实时进度**: WebSocket实时显示处理进度
## 运行截图界面
![image.png](https://codewithgpu-image-1310972338.cos.ap-beijing.myqcloud.com/212292-772624414-6Q7OJIE8PLg8HkgAGFDg.png)

![image.png](https://codewithgpu-image-1310972338.cos.ap-beijing.myqcloud.com/212292-71800356-4bwLdLL89dEa4KLuT97a.png)

## 📋 系统要求

- Python 3.12
- CUDA支持的GPU（推荐NVIDIA显卡，至少4GB显存）
- ComfyUI后端服务
- 磁盘空间：至少5GB用于模型文件和输出

## 🛠️ 安装说明

### 1. 环境准备

确保已安装Miniconda并创建了py312环境：

```bash
# 检查环境是否存在
conda info --envs

# 如果不存在，创建新环境
conda create -n py312 python=3.12
conda activate py312

# 安装依赖
pip install gradio pyyaml requests websocket-client tqdm psutil
```

### 2. ComfyUI后端准备

ComfyUI后端已经安装在 `/root/ComfyUI` 目录：

```bash
# 检查ComfyUI目录
ls -la /root/ComfyUI

# 如果需要启动ComfyUI（由启动脚本自动处理）
cd /root/ComfyUI
conda activate py312
python main.py --listen 0.0.0.0 --port 8188
```

### 3. 项目结构

```
GFlowUI/
├── app.py                      # 主程序入口
├── start_app.sh               # 启动脚本（推荐使用）
├── frontend/                  # 前端代码
│   ├── common.py             # Gradio界面定义
│   ├── to_api.py             # API调用和通信
│   ├── config_files/         # 配置文件
│   │   ├── seedvr2_config.yaml # 核心功能配置
│   │   └── seedvr2_ex.yaml   # 使用说明和示例
│   └── workflow_files/       # ComfyUI工作流文件
│       ├── SeedVR2_VideoUpscaler_api.json # 视频放大工作流
│       └── SeedVR2_ImageUpscaler_api.json # 图片放大工作流
├── func/                     # 功能模块
├── outputs/                  # 输出目录（自动创建）
└── README.md
```

## 🚀 快速开始

### 方法一：使用启动脚本（推荐）

```bash
# 进入项目目录
cd /root/GFlowUI

# 运行启动脚本
./start_app.sh
```

启动脚本会自动：
- 🔧 检测并清理7860端口占用
- 🔄 检测ComfyUI后端状态，必要时自动启动
- 🚀 启动GFlowUI前端服务
- 📋 显示启动状态和访问地址

### 方法二：手动启动

#### 1. 启动ComfyUI后端

```bash
cd /root/ComfyUI
conda activate py312
python main.py --listen 0.0.0.0 --port 8188
```

#### 2. 启动GFlowUI前端

```bash
cd /root/GFlowUI
conda activate py312
python app.py --port 7860 --backend-url http://127.0.0.1:8188
```

### 3. 访问界面

启动后在浏览器访问：`http://localhost:7860`

## 📖 详细使用步骤

### 步骤1：启动服务

```bash
# 使用启动脚本一键启动
cd /root/GFlowUI
./start_app.sh
```

等待看到以下提示表示启动成功：
```
✅ 所有检查完成，正在启动前端服务...
🚀 正在启动GFlowUI前端界面...
Running on local URL:  http://0.0.0.0:7860
```

### 步骤2：选择处理模式

进入界面后，你会看到一个双模式选择器：

- **🎬 视频放大** - 处理视频文件
- **🖼️ 图片放大** - 处理图片文件

### 步骤3：视频放大使用

#### 3.1 上传视频文件
1. 选择"🎬 视频放大"模式
2. 点击"上传视频文件"按钮
3. 支持格式：MP4, AVI, MOV, MKV
4. 文件大小建议：100MB以内
5. 建议时长：30秒以内

#### 3.2 设置处理参数
- **目标分辨率**：选择输出分辨率
  - 480p, 720p, 1080p, 1440p, 2160p
  - 建议选择比原视频高2-4倍
- **批处理大小**：每帧处理的批次数
  - 可选：1, 2, 3, 4, 5, 8, 10
  - 批次越大处理越快，但占用显存更多
  - 推荐：5（平衡速度和显存）
- **输出帧率**：保持与原视频相同或自定义
  - 可选：24, 25, 30, 50, 60 FPS
- **随机种子**：影响处理的随机性（0-4294967295）

#### 3.3 开始处理
1. 点击"开始处理"按钮
2. 等待处理完成（显示实时进度）
3. 处理完成后自动下载结果

### 步骤4：图片放大使用

#### 4.1 上传图片文件
1. 选择"🖼️ 图片放大"模式
2. 点击"上传图片文件"按钮
3. 支持格式：JPG, JPEG, PNG, BMP, WEBP

#### 4.2 设置处理参数
- **目标分辨率**：选择输出分辨率
  - 可选：480, 720, 1080, 1440, 2160
- **批处理大小**：推荐1
- **随机种子**：影响处理的随机性

#### 4.3 开始处理
1. 点击"开始处理"按钮
2. 等待处理完成
3. 处理完成后自动下载结果

## ⚙️ 配置文件说明

### seedvr2_config.yaml

核心功能配置文件：

```yaml
SeedVR2-VideoUpscaler:
    model_type: VideoUpscaler
    model_dl:
        repo_id: seedvr2-models
        basic_dir: models/video_upscaler
        files:
            seedvr2_ema_7b-Q3_K_M.gguf: seedvr2_ema_7b-Q3_K_M.gguf

    # 支持的输出分辨率
    resolution_list: [480, 720, 1080, 1440, 2160]

    # 批处理大小选项
    batch_size_options: [1, 2, 3, 4, 5, 8, 10]

    # 帧率选项
    frame_rate_options: [24, 25, 30, 50, 60]
```

### seedvr2_ex.yaml

使用说明和参数提示：

```yaml
main_name: SeedVR2 Video Upscaler
main_description: 基于SeedVR2的专业视频超分辨率放大工具

usage_tips:
    - "上传视频文件大小建议在100MB以内"
    - "处理时间与视频长度和目标分辨率成正比"
    - "首次使用会下载模型文件，请耐心等待"
    - "支持的视频格式：MP4, AVI, MOV, MKV"
    - "建议原始视频分辨率在480p-720p之间效果最佳"

parameter_tips:
    new_resolution:
        description: "目标输出分辨率"
        default: 720
        tip: "建议选择比原视频高2-4倍的分辨率"

    batch_size:
        description: "批处理帧数"
        default: 5
        tip: "批次越大处理越快，但占用显存更多"
```

## 📊 性能优化建议

### GPU优化
- **显存要求**：至少4GB显存，推荐8GB以上
- **批处理大小**：根据显存大小调整，小显存设备使用1-3
- **分辨率选择**：首次使用建议从720p开始测试

### 处理速度
- **视频长度**：建议不超过30秒，处理时间与长度成正比
- **分辨率选择**：越高分辨率处理时间越长
- **批处理**：适当增加批处理大小可提高处理速度

### 文件优化
- **格式选择**：MP4格式处理效率最高
- **压缩率**：避免过度压缩的视频文件
- **清晰度**：原视频越清晰，放大效果越好

## 🔧 故障排除

### 常见问题

#### 1. 端口占用错误
```bash
# 查看端口占用
netstat -tlnp | grep :7860

# 或使用Python脚本
python -c "import psutil; [print(p.pid, p.name()) for p in psutil.process_iter() if any(c.laddr.port in [7860, 8188] for c in p.connections() if hasattr(c.laddr, 'port'))]"
```

#### 2. ComfyUI连接失败
```bash
# 检查ComfyUI状态
curl http://localhost:8188/system_stats

# 手动启动ComfyUI
cd /root/ComfyUI && conda activate py312 && python main.py --listen 0.0.0.0 --port 8188
```

#### 3. 依赖包错误
```bash
# 重新安装依赖
conda activate py312
pip install --force-reinstall gradio pyyaml requests websocket-client tqdm psutil
```

#### 4. 权限问题
```bash
# 确保启动脚本有执行权限
chmod +x start_app.sh

# 检查文件权限
ls -la *.py *.sh
```

### 日志查看

- **ComfyUI后端日志**: `/tmp/comfyui.log`
- **前端错误日志**: 控制台输出
- **模型下载日志**: 查看控制台输出

### 性能问题

#### 显存不足
- 减少批处理大小
- 降低目标分辨率
- 分批处理长视频

#### 处理速度慢
- 增加批处理大小
- 使用更高性能的GPU
- 缩短视频长度

## 🚨 重要提示

1. **首次使用**：首次运行会自动下载SeedVR2模型文件（约1-2GB），请耐心等待
2. **文件大小**：建议上传文件不超过100MB
3. **处理时间**：根据视频长度和分辨率，处理时间从几秒到几分钟不等
4. **网络要求**：确保网络连接稳定，用于模型下载
5. **存储空间**：确保磁盘有足够空间存储模型文件和输出结果

## 📞 技术支持

如果遇到问题：
1. 查看日志文件
2. 检查硬件要求
3. 确认依赖包安装正确
4. 参考故障排除部分

## 📄 版本信息

- **版本**: 2.0.0
- **更新日期**: 2025年
- **基于技术**: ComfyUI + SeedVR2 + Gradio
- **Python版本**: 3.12
- **支持系统**: Linux (Ubuntu 22.04+)

## 📝 更新日志

### v2.0.0 (2024年)
- ✅ 移除图像生成功能
- ✅ 专注于图片和视频超分辨率放大
- ✅ 简化界面设计，单Tab展示所有功能
- ✅ 优化SeedVR2集成
- ✅ 增强错误处理和用户提示

### v1.0.0 (基础版本)
- 🎨 图像生成功能
- 🎬 视频放大功能
- 🖥️ 基础Web界面

---

**注意**：本项目基于开源技术栈构建，仅供学习和研究使用。请遵守相关许可证协议。
