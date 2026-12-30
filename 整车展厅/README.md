# 中国重汽 HOWO 三轴牵引车 · 整车展厅

用近期版本的 Chrome 或 Edge 直接打开 **中国重汽-整车展厅.html**。页面包含展示图片、动画帧、三维模型和 Three.js，支持离线展示。

- 点击「播放装配」观看十二步装配。进度条支持拖动，两侧的步进按钮可跳转。选择「整车」「动力」「后桥」浏览棚拍画面。
- 「3D 交互」加载实时模型，拖动旋转，滚轮或双指缩放，点选部件或底部名称单独查看。按 Esc 或点击返回可还原总览。实时模式需要 WebGL 2，反射和玻璃效果与棚拍图有差异。
- 「总成拆解」返回棚拍起始画面。离线展示前建议在实际大屏设备上测试全屏操作和流畅度。

## 文件

| 文件 | 用途 |
| --- | --- |
| HOWO-Tractor.blend | Blender 4.5 LTS 工程，含棚拍灯光、相机和装配关键帧。第 1 帧为拆解，第 338 帧后为合拢 |
| HOWO-Tractor.glb | 123 万三角面，保留独立部件和动画，供三维软件使用 |
| HOWO-Web.glb | 55 万三角面，按运动分组和材质合并网格后减面，供网页使用 |
| HOWO-Assembly.mp4 | 约 13 秒的无声装配演示，1152 × 648，12 帧/秒 |
| 01 至 04 的 PNG | 拆解、整车及动力系统、后桥近景 |
| viewer.html、viewer.js | 网页源模板，预览时请打开中文文件名的成品 |

两个 GLB 均含一条装配动画。18 个运动节点按 `extras.assembly` 归入 01 至 12 组，允许左右零件和前后桥分别移动。模型以米为单位，GLB 的 Y 轴朝上，车头朝 +Z。车身采用用户确认的银灰色棚拍样件造型，按实车参考选择单前桥、双后桥及十条轮胎。

这是用于展厅讲解的外观与装配示意。动力、管路、传动及安装位置参照常见结构建模，未按厂商 CAD、BOM 或工艺文件核对，未做干涉分析。展示顺序及轨迹不作为生产、维修依据。

## 在现有容器中重新生成

在本目录运行以下命令。建模和打包会覆盖同名输出，修改前可先另存版本。帧目录使用新路径，避免 motion.py 跳过已有的帧。

```bash
source /opt/truck-dev/activate
blender -b -t 12 --python-exit-code 1 -P build.py -- all
node optimize.cjs
frames=$(mktemp -d)
blender -b HOWO-Tractor.blend -t 12 --python-exit-code 1 -P motion.py -- "$frames"
python3 pack.py "$frames"
node check.cjs
```

用支持 libx264 的 FFmpeg 可从同一组图像生成视频。容器内也可通过 `uv run --with imageio-ffmpeg python -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())'` 获取编码器路径。

```bash
ffmpeg -framerate 12 -i "$frames/%03d.png" -an -c:v libx264 -crf 15 -pix_fmt yuv420p -movflags +faststart HOWO-Assembly.mp4
```

依赖位于容器的 /opt/truck-dev。可通过 TRUCK_MODULES 指定其他 node_modules 路径。棚拍环境源自 Blender 内置 studio.exr，由 Greg Zaal / Poly Haven 以 CC0 发布。网页内嵌 Three.js r170，保留 MIT 许可声明。
