# 🐾 汪汪指针 DogPaw Cursors

以拉布拉多犬爪印为原型的 Windows 鼠标指针主题 · 15 枚 · 纯 Python 生成 · 开箱即用

![设计总览](design/design_preview.png)

**三套配色**：A · 黄金拉布拉多 / B · 巧克力拉布拉多 / C · 黑色拉布拉多（同一造型，改常量即可扩展新色）

| 黄金 A | 巧克力 B | 黑色 C |
|---|---|---|
| ![A](output/DogPawCursors_A/_成品预览.png) | ![B](output/DogPawCursors_B/_成品预览.png) | ![C](output/DogPawCursors_C/_成品预览.png) |

**亮点**

- 🦴 忙碌等待是一根**原地旋转的大骨头**，后台运行是爪子 + 金色进度环（.ani 8 帧 @10fps）
- 🐾 主箭头是一只左倾 36° 的狗爪，左上趾尖即热点，方向感与系统箭头一致
- 🎨 15 枚指针由同一套 32×32 网格几何数据驱动：Pillow 8× 超采样渲染，改配色只改 5 个常量
- 📦 含 32px（小尺寸）与 48px 两种尺寸版本，附 `.inf` 一键安装包与 PowerShell 即时应用脚本
- ✅ 指针二进制（CUR/ANI）完全手写打包，已通过系统 `LoadCursorFromFile` 全量验证

> 当前电脑已安装 **A · 黄金拉布拉多（32px）**。

## 文件夹结构

```
PC_mouse/
├── generate_cursors.py      生成器：几何数据 -> .cur/.ani + 安装文件
├── install_cursors.py       安装器：一键应用 / 恢复默认（双保险立即生效）
├── design/                  设计阶段产物
│   ├── design_preview.html  交互式设计稿（三套配色可切换预览）
│   └── design_preview.png   设计稿整页截图
└── output/                  生成的成品（可直接分发）
    ├── DogPawCursors_A/     A · 黄金拉布拉多（32px 单尺寸，与当前安装一致）
    ├── DogPawCursors_B/     B · 巧克力拉布拉多（32+48 双尺寸）
    └── DogPawCursors_C/     C · 黑色拉布拉多（32+48 双尺寸）
```

每个 `DogPawCursors_*` 内含：13 枚静态 `.cur`、2 枚动画 `.ani`（忙碌=旋转骨头 / 后台=爪子+进度环）、
`INSTALL.inf`（右键安装）、`应用指针.ps1`（右键运行即整套应用）、`使用说明.md`、`_成品预览.png`。

## 快速开始（给想用的人）

**方式一 · 图形界面（推荐）**：下载本仓库，进入 `output/DogPawCursors_A`，右键 `应用指针.ps1` →「使用 PowerShell 运行」，立即生效。
若提示执行策略限制：管理员 PowerShell 执行 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` 后重试。

**方式二 · 右键安装**：右键 `INSTALL.inf` →「安装」，然后到 控制面板 → 鼠标 → 指针 确认方案已选中。

**方式三 · Python 脚本**：

```bash
pip install pillow
python install_cursors.py --scheme A      # A=黄金 B=巧克力 C=黑色，立即生效
python install_cursors.py --restore-default   # 恢复 Windows 默认
```

## 常用命令

```bash
# 安装 / 切换配色（A=黄金 B=巧克力 C=黑色），立即生效
python install_cursors.py --scheme A

# 恢复 Windows 默认指针
python install_cursors.py --restore-default

# 重新生成（改造型/配色后运行；--sizes 32 只出小尺寸）
python generate_cursors.py --scheme A --sizes 32
```

## 指针对照（15 枚）

| 系统项 | 文件 | 造型 |
|---|---|---|
| 正常选择 Arrow | arrow.cur | 爪子左倾 36°，左上趾尖=热点 |
| 帮助选择 Help | help.cur | 主爪 + 问号 |
| 后台运行 AppStarting | work.ani | 爪子 + 金色进度环（动画）|
| 忙碌 Wait | busy.ani | 大骨头原地旋转（8 帧动画）|
| 精度选择 Crosshair | cross.cur | 细十字 + 中心爪垫 |
| 文本选择 IBeam | text.cur | 工字梁 + 中心爪垫点 |
| 手写 NWPen | pen.cur | 斜握铅笔 + 爪印章 |
| 不可用 No | no.cur | 爪子 + 红色禁止圈 |
| 垂直/水平/对角调整 | v/h/d1/d2Resize.cur | 双向箭头 + 爪垫轴心 |
| 移动 SizeAll | move.cur | 四向箭头 + 爪垫居中 |
| 备选选择 UpArrow | up.cur | 伸爪手型（馒头爪 + 肉豆）|
| 链接选择 Hand | link.cur | 伸爪 + 右下角小箭头 |

## 技术备忘

- 渲染：Pillow 8× 超采样，32×32 网格几何数据与 `design/design_preview.html` 完全一致
- 三套配色只差 `SCHEMES` 常量：被毛 fur / 肉垫 pad / 描边 out / 点缀金 acc / 骨头白 bone
- 安装原理：写 `HKCU\Control Panel\Cursors` 注册表 + `SPI_SETCURSORS`；
  部分 Win11 上 SPI 不真正切换，脚本自动降级为 `SetSystemCursor` 直接替换系统光标表
- 已知限制：手写笔（NWPen）与帮助（Help）无即时替换通道，注销/重登后由注册表生效
- 想出新款（猫爪等）：复制 `SCHEMES` 一项改五个颜色即可整套重出

## License

MIT — 详见 [LICENSE](LICENSE)。指针造型与生成代码可自由使用与修改，欢迎提交新配色 PR 🐾
