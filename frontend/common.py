import gradio as gr
import os
import json
import random
import shutil
import importlib
from func import functions, model_dl

self_dir = os.path.abspath(os.path.dirname(__file__))
workflow_dir = os.path.join(self_dir, 'workflow_files')
config_dir = os.path.join(self_dir, 'config_files')

# 加载SeedVR2配置
seedvr2_config = functions.load_config(os.path.join(config_dir, 'seedvr2_config.yaml'))

# SeedVR2配置
seedvr2_ex_config = functions.load_config(os.path.join(config_dir, 'seedvr2_ex.yaml'))

# 获取GPU信息
gpu_info = functions.get_gpu_info()

div_line = "-" * 50

def edit_seedvr2_workflow(video_file, new_resolution, batch_size, frame_rate, seed):
    # 使用SeedVR2_VideoUpscaler_api.json工作流
    workflow_file = 'SeedVR2_VideoUpscaler_api.json'
    workflow_path = os.path.join(workflow_dir, workflow_file)
    with open(workflow_path, "r") as f:
        workflow = json.load(f)

    # 修改SeedVR2工作流参数
    workflow["1"]["inputs"]["video"] = video_file  # 输入视频文件

    # 确保种子值在有效范围内 (0 - 4294967295)
    valid_seed = seed % 4294967295 if seed > 4294967295 else seed
    workflow["4"]["inputs"]["seed"] = int(valid_seed)  # 随机种子

    workflow["4"]["inputs"]["new_resolution"] = int(new_resolution)  # 目标分辨率
    workflow["4"]["inputs"]["batch_size"] = int(batch_size)  # 批处理大小
    workflow["3"]["inputs"]["frame_rate"] = int(frame_rate)  # 输出帧率

    return workflow

def edit_seedvr2_image_workflow(image_file, new_resolution, batch_size, seed):
    # 使用SeedVR2_ImageUpscaler_api.json工作流
    workflow_file = 'SeedVR2_ImageUpscaler_api.json'
    workflow_path = os.path.join(workflow_dir, workflow_file)
    with open(workflow_path, "r") as f:
        workflow = json.load(f)

    # 修改SeedVR2图片放大工作流参数
    workflow["2"]["inputs"]["image"] = image_file  # 输入图片文件

    # 确保种子值在有效范围内 (0 - 4294967295)
    valid_seed = seed % 4294967295 if seed > 4294967295 else seed
    workflow["1"]["inputs"]["seed"] = int(valid_seed)  # 随机种子

    workflow["1"]["inputs"]["new_resolution"] = int(new_resolution)  # 目标分辨率
    workflow["1"]["inputs"]["batch_size"] = int(batch_size)  # 批处理大小

    return workflow


def video_upscale_generate(_url_input, _app_path_input, video_file, new_resolution, batch_size, frame_rate, seed):
    from frontend import to_api
    importlib.reload(to_api)

    if not video_file:
        gr.Warning("请先上传视频文件")
        return None

    # 处理视频文件路径 - 使用绝对路径
    if hasattr(video_file, 'name'):
        # Gradio文件对象
        video_filename = os.path.basename(video_file.name)
        video_path = video_file.name
    else:
        # 字符串路径
        video_filename = os.path.basename(str(video_file))
        video_path = str(video_file)

    # 确保种子值在有效范围内
    if seed > 4294967295:
        seed = seed % 4294967295

    gr.Info("视频处理任务已提交，请耐心等待...", duration=5)
    print(f"开始处理视频: {video_filename}")
    print(f"视频路径: {video_path}")
    print(f"目标分辨率: {new_resolution}p")
    print(f"批处理大小: {batch_size}")
    print(f"帧率: {frame_rate}")
    print(f"种子: {seed}")

    try:
        # 使用绝对路径作为工作流中的视频参数
        workflow = edit_seedvr2_workflow(video_path, new_resolution, batch_size, frame_rate, seed)

        # 打印工作流以便调试
        print("工作流内容:")
        print(json.dumps(workflow, indent=2, ensure_ascii=False))

        output_file_path_list = to_api.implement(workflow, _url_input, _app_path_input)

        if output_file_path_list:
            video_result_path = output_file_path_list[0] if isinstance(output_file_path_list, list) else output_file_path_list

            # 复制到工作目录
            output_dir = os.path.join(os.getcwd(), "outputs")
            os.makedirs(output_dir, exist_ok=True)

            filename = os.path.basename(video_result_path)
            target_path = os.path.join(output_dir, filename)
            shutil.copy(video_result_path, target_path)
            print("处理完成的视频已保存到：", target_path)
            print(div_line)

            return target_path
        else:
            gr.Error("视频处理失败，请检查输入文件")
            return None

    except Exception as e:
        print(f"视频处理出错: {e}")
        print(f"错误类型: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        gr.Error(f"处理失败: {e}")
        return None

js_func = """
function refresh() {
    const url = new URL(window.location);

    if (url.searchParams.get('__theme') !== 'dark') {
        url.searchParams.set('__theme', 'dark');
        window.location.href = url.href;
    }
}
"""
# js_func = None

generate_btn_css="""
.custom-btn {
    height: 98px;
    font-size: 18px;
}
"""

# 如果是热加载，不能放 def 里面的
def gradio_ui(app_url, back_app_path):

    with gr.Blocks(theme="soft", js=js_func, css=generate_btn_css) as demo:
        gr.HTML(f"""
        <div style="display: flex; align-items: center; justify-content: flex-start; gap: 12px; margin-bottom: 1.5em;">
          <img src="https://codewithgpu-image-1310972338.cos.ap-beijing.myqcloud.com/80455-874446925-MxeXEK30S9C1UZnXeiwr.png"
               alt="Logo" style="height: 48px; auto;">
          <div>
            <div style="font-size: 22px; font-weight: bold;">GFlowUI - 基于SeedVR2的视频超分辨率放大工具</div>
            <div style="font-size: 14px; color: gray;">支持图片放大和视频放大</div>
            <div style="font-size: 14px; color: gray;">二次开发By科哥 微信：312088415</div>
          </div>
        </div>
        """)

        with gr.Tabs():
            # Tab 1: 视频放大
            with gr.TabItem("🎬 视频放大"):
                # 获取SeedVR2配置
                seedvr2_model_config = seedvr2_config.get('SeedVR2-VideoUpscaler', {})
                resolution_options = seedvr2_model_config.get('resolution_list', [480, 720, 1080])
                batch_options = seedvr2_model_config.get('batch_size_options', [1, 2, 3, 4, 5])
                frame_rate_options = seedvr2_model_config.get('frame_rate_options', [24, 25, 30])

                # 模式选择和GPU信息显示
                with gr.Row():
                    with gr.Column(scale=2):
                        mode_selection = gr.Radio(
                            choices=["🖼️ 图片放大", "🎬 视频放大"],
                            label="选择处理模式",
                            value="🖼️ 图片放大",
                            scale=1
                        )

                    with gr.Column(scale=1):
                        gpu_info_display = gr.HTML(f"""
                        <div style="font-size: 12px; color: #666; background: #f0f0f0; padding: 8px; border-radius: 4px;">
                            <strong>💻 GPU信息:</strong><br>
                            {gpu_info['name']}<br>
                            {gpu_info['memory_gb']:.1f}GB 显存
                        </div>
                        """)

                # 视频放大内容
                video_mode_row = gr.Column(visible=False)
                with video_mode_row:
                    with gr.Row():
                        with gr.Column(scale=3):
                            gr.Markdown("### 📹 视频上传")
                            video_input = gr.File(label="上传视频文件", file_types=[".mp4", ".avi", ".mov", ".mkv"])

                            # 添加视频预览
                            video_preview = gr.Video(label="视频预览", height=200, show_download_button=False, interactive=False)
                            gr.Markdown("*上传后自动预览，支持MP4、AVI、MOV、MKV格式*")

                            gr.Markdown("### ⚙️ 处理参数")
                            with gr.Group():
                                new_resolution = gr.Dropdown(choices=resolution_options, label="目标分辨率", value=720)
                                batch_size_vr2 = gr.Dropdown(choices=batch_options, label="批处理大小", value=5)
                                frame_rate = gr.Dropdown(choices=frame_rate_options, label="输出帧率", value=25)

                            # 智能推荐信息显示
                            video_recommendation_display = gr.HTML(f"""
                            <div style="font-size: 11px; color: #888; background: #f8f8f8; padding: 6px; border-radius: 4px; margin-top: 8px;">
                                <strong>🤖 AI推荐配置:</strong><br>
                                选择分辨率后将自动推荐最佳参数
                            </div>
                            """)

                            with gr.Row():
                                seed_vr2 = gr.Number(value=random.randint(1, 4294967295), label='随机种子', precision=0, step=1, minimum=0, maximum=4294967295)

                        with gr.Column(scale=10, min_width=320):
                            with gr.Row():
                                with gr.Column(scale=8):
                                    gr.Markdown("### 📋 使用说明")
                                    usage_tips = seedvr2_ex_config.get('usage_tips', [])
                                    tips_text = "\n".join([f"• {tip}" for tip in usage_tips])
                                    gr.Markdown(tips_text)

                                with gr.Column(scale=1, min_width=160):
                                    upscale_btn = gr.Button("开始处理", variant="primary", elem_classes="custom-btn")

                            video_output = gr.Video(label="处理结果", height=450, show_download_button=True, interactive=False)

                # 图片放大内容
                image_mode_row = gr.Column(visible=True)
                with image_mode_row:
                    with gr.Row():
                        with gr.Column(scale=3):
                            gr.Markdown("### 🖼️ 图片上传")
                            image_input = gr.File(label="上传图片文件", file_types=[".jpg", ".jpeg", ".png", ".bmp", ".webp"])

                            # 添加图片预览
                            image_preview = gr.Image(label="图片预览", height=200, interactive=False, show_download_button=False)
                            gr.Markdown("*上传后自动预览，支持JPG、PNG、BMP、WEBP格式*")

                            gr.Markdown("### ⚙️ 处理参数")
                            with gr.Group():
                                new_resolution_img = gr.Dropdown(choices=resolution_options, label="目标分辨率", value=720)
                                batch_size_img = gr.Dropdown(choices=batch_options, label="批处理大小", value=1)

                            # 智能推荐信息显示
                            image_recommendation_display = gr.HTML(f"""
                            <div style="font-size: 11px; color: #888; background: #f8f8f8; padding: 6px; border-radius: 4px; margin-top: 8px;">
                                <strong>🤖 AI推荐配置:</strong><br>
                                选择分辨率后将自动推荐最佳参数
                            </div>
                            """)

                            with gr.Row():
                                seed_img = gr.Number(value=random.randint(1, 4294967295), label='随机种子', precision=0, step=1, minimum=0, maximum=4294967295)

                        with gr.Column(scale=10, min_width=320):
                            with gr.Row():
                                with gr.Column(scale=8):
                                    gr.Markdown("### 📋 使用说明")
                                    img_usage_tips = [
                                        "上传图片选择目标分辨率",
                                        "选择合适的批处理大小",
                                        "点击开始处理等待结果"
                                    ]
                                    tips_text = "\n".join([f"• {tip}" for tip in img_usage_tips])
                                    gr.Markdown(tips_text)

                                with gr.Column(scale=1, min_width=160):
                                    upscale_img_btn = gr.Button("开始处理", variant="primary", elem_classes="custom-btn")

                            image_result = gr.Image(label="处理结果", height=450, show_download_button=True, interactive=False)

        # 隐藏的传递参数
        _url_input = gr.Textbox(value=app_url, visible=False)
        _app_path_input = gr.Textbox(value=back_app_path, visible=False)

  
        # 模式切换事件绑定
        mode_selection.change(
            fn=lambda mode: gr.update(visible=mode == "🖼️ 图片放大"),
            inputs=[mode_selection],
            outputs=[image_mode_row]
        )
        mode_selection.change(
            fn=lambda mode: gr.update(visible=mode == "🎬 视频放大"),
            inputs=[mode_selection],
            outputs=[video_mode_row]
        )

        # 视频预览事件绑定
        def update_video_preview(video_file):
            if video_file:
                if hasattr(video_file, 'name'):
                    return video_file.name
                else:
                    return video_file
            return None

        video_input.change(
            fn=update_video_preview,
            inputs=[video_input],
            outputs=[video_preview]
        )

        # 视频放大事件绑定
        upscale_btn.click(
            fn=video_upscale_generate,
            inputs=[_url_input, _app_path_input, video_input, new_resolution, batch_size_vr2, frame_rate, seed_vr2],
            outputs=[video_output]
        )

        # 图片放大事件绑定
        def image_upscale_generate(_url_input, _app_path_input, image_file, new_resolution, batch_size, seed):
            from frontend import to_api
            importlib.reload(to_api)

            if not image_file:
                gr.Warning("请先上传图片文件")
                return None

            # 处理图片文件路径 - 使用绝对路径
            if hasattr(image_file, 'name'):
                # Gradio文件对象
                image_filename = os.path.basename(image_file.name)
                image_path = image_file.name
            else:
                # 字符串路径
                image_filename = os.path.basename(str(image_file))
                image_path = str(image_file)

            # 确保种子值在有效范围内
            if seed > 4294967295:
                seed = seed % 4294967295

            gr.Info("图片处理任务已提交，请耐心等待...", duration=5)
            print(f"开始处理图片: {image_filename}")
            print(f"图片路径: {image_path}")
            print(f"目标分辨率: {new_resolution}")
            print(f"批处理大小: {batch_size}")
            print(f"种子: {seed}")

            try:
                # 使用绝对路径作为工作流中的图片参数
                workflow = edit_seedvr2_image_workflow(image_path, new_resolution, batch_size, seed)

                # 打印工作流以便调试
                print("工作流内容:")
                print(json.dumps(workflow, indent=2, ensure_ascii=False))

                output_file_path_list = to_api.implement(workflow, _url_input, _app_path_input)

                if output_file_path_list:
                    image_result_path = output_file_path_list[0] if isinstance(output_file_path_list, list) else output_file_path_list

                    # 复制到工作目录
                    output_dir = os.path.join(os.getcwd(), "outputs")
                    os.makedirs(output_dir, exist_ok=True)

                    filename = os.path.basename(image_result_path)
                    target_path = os.path.join(output_dir, filename)
                    shutil.copy(image_result_path, target_path)
                    print("处理完成的图片已保存到：", target_path)
                    print(div_line)

                    return target_path
                else:
                    gr.Error("图片处理失败，请检查输入文件")
                    return None

            except Exception as e:
                print(f"图片处理出错: {e}")
                print(f"错误类型: {type(e).__name__}")
                import traceback
                traceback.print_exc()
                gr.Error(f"处理失败: {e}")
                return None

        # 智能推荐事件处理函数
        def update_video_recommendation(resolution):
            if resolution:
                config = functions.get_recommended_config(int(resolution), gpu_info, mode='video')
                return f"""
                <div style="font-size: 11px; color: #333; background: #e8f4fd; padding: 8px; border-radius: 4px; margin-top: 8px;">
                    <strong>🤖 AI推荐配置:</strong><br>
                    <strong>批处理大小:</strong> {config['batch_size']} 帧<br>
                    <strong>帧率:</strong> {config['frame_rate']} FPS<br>
                    <strong>复杂度:</strong> {config['complexity']:.1f}/8.0<br>
                    <small>{config['info']}</small>
                </div>
                """
            return f"""
            <div style="font-size: 11px; color: #888; background: #f8f8f8; padding: 6px; border-radius: 4px; margin-top: 8px;">
                <strong>🤖 AI推荐配置:</strong><br>
                选择分辨率后将自动推荐最佳参数
            </div>
            """

        def update_image_recommendation(resolution):
            if resolution:
                config = functions.get_recommended_config(int(resolution), gpu_info, mode='image')
                return f"""
                <div style="font-size: 11px; color: #333; background: #fff2e8; padding: 8px; border-radius: 4px; margin-top: 8px;">
                    <strong>🤖 AI推荐配置:</strong><br>
                    <strong>批处理大小:</strong> {config['batch_size']} 张<br>
                    <strong>复杂度:</strong> {config['complexity']:.1f}/8.0<br>
                    <small>{config['info']}</small>
                </div>
                """
            return f"""
            <div style="font-size: 11px; color: #888; background: #f8f8f8; padding: 6px; border-radius: 4px; margin-top: 8px;">
                <strong>🤖 AI推荐配置:</strong><br>
                选择分辨率后将自动推荐最佳参数
            </div>
            """

        # 分辨率变化时更新推荐信息
        new_resolution.change(
            fn=update_video_recommendation,
            inputs=[new_resolution],
            outputs=[video_recommendation_display]
        )

        new_resolution_img.change(
            fn=update_image_recommendation,
            inputs=[new_resolution_img],
            outputs=[image_recommendation_display]
        )

        # 图片预览事件绑定
        def update_image_preview(image_file):
            if image_file:
                if hasattr(image_file, 'name'):
                    return image_file.name
                else:
                    return image_file
            return None

        image_input.change(
            fn=update_image_preview,
            inputs=[image_input],
            outputs=[image_preview]
        )

        upscale_img_btn.click(
            fn=image_upscale_generate,
            inputs=[_url_input, _app_path_input, image_input, new_resolution_img, batch_size_img, seed_img],
            outputs=[image_result]
        )

    return demo

if __name__ == "__main__":
    demo.launch()

