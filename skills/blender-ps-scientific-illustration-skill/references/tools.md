# 运行与复核

按[软件选择与制作](06-blender-photoshop.md)选择工具。下列脚本仅在需要 Blender 建模、打包 PSD 或检查对应文件时使用，Illustrator 矢量图无需运行。示例数值仅作演示。所有命令在 Skill 目录作示例，输出必须改到当前项目有写入权限的新目录。Windows 用 PowerShell 时将 blender、python 换成实际可用的程序路径，带空格的路径用引号和调用运算符 & 。

## 一　生成示范工程

已用 Blender 5.2.2 LTS 的 Cycles CPU 后台运行。示范脚本仅用 Blender 自带模块。单独的后台进程不接收已有工程。要改用户文件，请在副本中调用第二节的函数。

```text
blender -b --factory-startup -t 8 --python-exit-code 1 -P scripts/example.py -- --out ./proof01 --width 800 --samples 12 --mode preview
blender -b --factory-startup -t 8 --python-exit-code 1 -P scripts/example.py -- --out ./study01 --width 1920 --samples 72 --mode all
```

- 每次选一个未使用的目录。选 scene 仅写工程，preview 再加揭膜图，all 再加其余三张状态图和黑白覆盖图。原始画幅 4∶3，宽度可设 320–8192。样本数范围 1–2048，按实际噪声调整。
- [example.py](../scripts/example.py) 和 [ball_stick.py](../scripts/ball_stick.py) 保持在同一个文件夹中。生成后的工程不依赖脚本、外部贴图或插件。打开 interface.blend，在大纲视图选择 02 集合中的 Schematic sites，在修改器面板调 Ball radius 和 Strut radius。需要看线框时在编辑模式显示叠加层。不要把球的视觉半径当成原子半径。
- 在 03 集合选择 Lifted polymer film，物体数据 → 形态键 → Flat。0 对应揭膜，1 对应平铺。两个端态按弧长构建。中间值是顶点插值，不代表有物理约束的剥离过程。修改器保留厚度和倒角。相机锁定，04 集合存放灯光和相机。
- 实例的蜂窝网有 33 个六边形、90 个独立节点和 122 条无向边。它是几何练习，没有晶型、材料、温度、时间或性能结论。根据研究资料替换模型和参数后才能用于研究表达。

| 文件 | 用途 |
| --- | --- |
| 01_substrate.png | 基底与金属接触，检查不变锚点 |
| 02_lattice.png | 加入球杆网络，检查杆件接入和周期边缘 |
| 03_flat.png | 平铺膜，查看透射后底层可辨性 |
| 04_peel.png | 揭膜状态，查看弧度、反光和遮挡 |
| 05_peel_mask.png | 揭膜轮廓覆盖图，白色限定调整区域，灰色保留抗锯齿。它不是光学透射率 |

## 二　将一张边表转成可改的球杆网

以下片段在 Blender 的 Python 环境内使用。把 scripts_dir 换成此 Skill 下 scripts 的绝对路径。写入用户工程前先留副本。此例只新增两个材质和一份闭合六边形网格。已有材质可直接传入。使用新的模块名避免与外部同名包冲突。

```python
import bpy, importlib.util, math
from pathlib import Path

scripts_dir = Path.cwd() / "scripts"  # 从 Skill 根目录运行，也可改为实际目录
spec = importlib.util.spec_from_file_location("local_science_graph", scripts_dir / "ball_stick.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
sites = [(math.cos(i*math.pi/3), math.sin(i*math.pi/3), 0.) for i in range(6)]
pairs = [(i, (i+1) % 6) for i in range(6)]
balls = bpy.data.materials.new("Site")
rods = bpy.data.materials.new("Link")
obj = g.make_graph("Hexagon", sites, pairs, balls, rods,
                   ball_radius=0.12, strut_radius=0.035)
```

这个示例应得到 6 球、6 杆。Blender 5.2.2 中可在生成对象的修改器面板调节两个半径。需要批量设置时，可在上段之后执行下列写法。其他版本先检查当前接口。

```python
mod = obj.modifiers[0]
sockets = mod.node_group.interface.items_tree
for label, r in (("Ball radius", 0.18), ("Strut radius", 0.06)):
    getattr(mod.properties.inputs, sockets[label].identifier).value = r
obj.update_tag()
bpy.context.view_layer.update()
```

点是有限数值的三维坐标，索引为从零开始的 Python 整数。共用端点要共用编号。通用函数仅适用于无向简单图和统一的两套材质。容差默认 1e-6 个建模单位。先把精确坐标缩放到数值稳定的范围，并记录换算因子。两点过近、同一边出现两次、回到自身的边或索引越界都会抛错。先回到来源判断原因。不要自动吞掉错误、推断化学键或把双键当作重复数据删掉。

## 三　将已配准的 PNG 打包为 PSD

[pack_psd.py](../scripts/pack_psd.py) 在普通 Python 环境运行。已用 Python 3.12 和 psd-tools 1.29.0 测试。需要 psd-tools 的 composite 扩展、PyPNG、NumPy 及 Pillow。若已有依赖可直接执行。确有需要时，在项目的独立环境中安装这些依赖，不修改 Blender 自带环境。

```text
python -m pip install "psd-tools[composite]==1.29.0" pypng
python scripts/pack_psd.py --out study01/interface.psd --show 04_peel --srgb study01/01_substrate.png study01/02_lattice.png study01/03_flat.png study01/04_peel.png study01/05_peel_mask.png
```

- 传入顺序为从底到顶。各文件名去掉扩展名后必须简短唯一。输入是相同宽高和位深的 8/16 位 RGBA、RGB 或单通道灰度 PNG。使用已统一色彩空间的图像。--srgb 仅标记已知 sRGB 输入，不转换色彩。没有此选项时不写入 ICC 配置。
- --show 使用完整文件主名，只有选定图层默认可见。用 Alt 单击图层眼睛单独查看一张状态。保留独立原始 PNG。大文件占用与尺寸、图层数成正比，本工具在内存生成并重读校验。在高分辨率或很多图层的情况下改用原生软件，必要时选 PSB。
- 输出是**整幅状态的像素图层**，其中黑白图也是一个隐藏像素层。若需给膜调色，显示 04，单独查看 05 并全选复制，隐藏 05，在 04 上方建立曲线或色相调整层，按 Alt 单击调整层的蒙版缩略图并粘贴，返回正常视图。仅显示 04 与调整层检查边缘。平铺状态另出专用遮罩，不能套用揭膜轮廓。先在位图上确认配色。需要保留材质真实反射时，定稿后回 Blender 调整。
- 包装工具拒绝覆盖现有 PSD。落盘前重读文档头、尺寸、位深、可见性和各层像素。此检查不等同于在指定 Photoshop 版本里实际打开，未做原生检查时如实说明。它不会自动产生智能对象、文字、原生调整层或矢量对象。

## 四　交付前快速验收

1. 重新打开 .blend，核实几何节点的两个半径可改，切换 Flat 后无穿插，外部依赖完整。交付比较图时锁定相机，输出每一张的相同底板边缘。
2. 按白底和暗底观察 PNG 透明边。核对覆盖图落在正确的揭膜轮廓，贴片弯曲处没有分离的亮边。检查影子是否合成两次。
3. 单独切换 PSD 的四种状态，图层位置不应变化，蒙版不遮盖主体。原始蒙版保留一份。若需要真正可改的标签，另用形状或文本层完成。
4. 实际项目按 [工程归档与复核](06-blender-photoshop.md) 交付。需要交付 Blender 工程时才合包，PNG 保留在原处。注明用途、已核查内容、动作假设和仍缺少的证据。不要把测试工程充当用户研究成果。
