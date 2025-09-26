# SeedVR2_VideoUpscaler 集成步骤记录

## 概述
本文档记录了如何基于SeedVR2_VideoUpscaler_api.json工作流创建WebUI前端页面的完整步骤。

## 步骤详解

### 步骤1: 分析工作流文件
**文件**: `/root/GFlowUI/frontend/workflow_files/SeedVR2_VideoUpscaler_api.json`

**工作流结构分析**:
- **节点1 (VHS_LoadVideo)**: 视频加载节点
  - 输入参数: `video`, `force_rate`, `custom_width`, `custom_height`, `frame_load_cap`, `skip_first_frames`, `select_every_nth`, `format`
  - 功能: 加载并预处理输入视频

- **节点3 (VHS_VideoCombine)**: 视频合并输出节点
  - 输入参数: `frame_rate`, `loop_count`, `filename_prefix`, `format`, `pix_fmt`, `crf`, `save_metadata`, `images`
  - 功能: 将处理后的帧序列合并为视频文件

- **节点4 (SeedVR2GGUF)**: 核心视频放大处理节点
  - 输入参数: `model`, `seed`, `new_resolution`, `batch_size`, `images`
  - 功能: 使用SeedVR2模型进行视频超分辨率处理

### 步骤2: 创建配置文件

#### 2.1 创建模型配置文件
**文件**: `/root/GFlowUI/frontend/config_files/seedvr2_config.yaml`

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

#### 2.2 创建示例配置文件
**文件**: `/root/GFlowUI/frontend/config_files/seedvr2_ex.yaml`

包含：
- 界面标题和描述
- 工作流模式配置
- 视频上传示例
- 参数说明
- 使用提示

### 步骤3: 修改前端代码支持多工作流

#### 3.1 更新导入和配置加载
在 `frontend/common.py` 中添加：
```python
# 加载SeedVR2配置
seedvr2_config = functions.load_config(os.path.join(config_dir, 'seedvr2_config.yaml'))
seedvr2_ex_config = functions.load_config(os.path.join(config_dir, 'seedvr2_ex.yaml'))
```

#### 3.2 添加SeedVR2工作流编辑函数
```python
def edit_seedvr2_workflow(video_file, new_resolution, batch_size, frame_rate, seed):
    # 加载和修改SeedVR2工作流
    workflow_file = 'SeedVR2_VideoUpscaler_api.json'
    # ... 参数映射逻辑
    return workflow
```

#### 3.3 添加视频处理函数
```python
def video_upscale_generate(_url_input, _app_path_input, video_file, new_resolution, batch_size, frame_rate, seed):
    # 视频上传处理
    # 工作流执行
    # 结果保存
    return target_path
```

### 步骤4: 更新UI界面支持Tab切换

#### 4.1 重构主界面布局
使用 `gr.Tabs()` 创建多Tab界面：
- **Tab 1**: 🎨 图像生成 (原有功能)
- **Tab 2**: 🎬 视频放大 (新增功能)

#### 4.2 设计视频放大Tab界面
**左侧控制面板**:
- 视频文件上传组件
- 目标分辨率选择
- 批处理大小设置
- 输出帧率选择
- 随机种子设置

**右侧显示区域**:
- 使用说明文档
- 视频结果播放器
- 开始处理按钮

#### 4.3 事件绑定
```python
# 视频放大事件绑定
upscale_btn.click(
    fn=video_upscale_generate,
    inputs=[_url_input, _app_path_input, video_input, new_resolution, batch_size_vr2, frame_rate, seed_vr2],
    outputs=[video_output]
)
```

### 步骤5: 配置文件命名规范

遵循项目命名规则：
- 模型配置: `{功能名}_config.yaml`
- 示例配置: `{功能名}_ex.yaml`

**重命名操作**:
```bash
mv seed_config.yaml -> seedvr2_config.yaml
mv seed_ex.yaml -> seedvr2_ex.yaml
```

### 步骤6: 参数映射关系

#### 工作流参数与UI组件映射：
| 工作流节点 | 参数名 | UI组件 | 说明 |
|------------|--------|---------|------|
| 节点1 | video | video_input | 上传的视频文件 |
| 节点4 | seed | seed_vr2 | 随机种子 |
| 节点4 | new_resolution | new_resolution | 目标分辨率 |
| 节点4 | batch_size | batch_size_vr2 | 批处理大小 |
| 节点3 | frame_rate | frame_rate | 输出帧率 |

### 步骤7: 文件结构更新

```
/root/GFlowUI/frontend/config_files/
├── wan_config.yaml          # 图像生成配置
├── wan_ex.yaml             # 图像生成示例
├── seedvr2_config.yaml     # 视频放大配置 (新增)
└── seedvr2_ex.yaml         # 视频放大示例 (新增)
```

## 关键技术要点

### 1. 配置文件动态加载
使用 `functions.load_config()` 动态加载YAML配置，支持多种工作流模式。

### 2. 工作流参数映射
通过JSON操作直接修改ComfyUI工作流节点参数，实现UI到API的参数传递。

### 3. 多Tab界面设计
使用Gradio的Tabs组件实现功能模块化，保持界面简洁。

### 4. 文件上传处理
使用 `gr.File()` 组件支持多种视频格式上传，并进行路径处理。

### 5. 错误处理机制
添加完善的异常捕获和用户提示，提升使用体验。

## 后续扩展方向

1. **支持更多工作流**: 按照相同模式可以轻松添加新的AI工作流
2. **批量处理**: 支持多个视频文件的批量处理
3. **预览功能**: 添加视频预览和进度显示
4. **参数预设**: 提供常用参数组合的快速选择
5. **格式转换**: 支持更多输入输出视频格式

## 测试验证

通过以下方式验证功能：
1. 模块导入测试
2. 配置文件加载测试
3. UI组件渲染测试
4. 工作流执行测试
5. 文件保存测试

这种模块化的设计方式使得添加新功能变得简单且可维护。