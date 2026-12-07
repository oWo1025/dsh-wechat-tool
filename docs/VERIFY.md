# 改动核验清单

> 目的：把「Node 测试全绿、真实插件里却完全不生效」这类问题挡在推送之前。
> 背景：1.4.0 的标题装饰就踩过一次——客户端 vendor 沙箱漏绑 `WeHeading`，
> 所有单元测试都过，但插件里预览、缩略图、右侧装饰全部无效。

## 每次改动后必须跑（30 秒）

```powershell
cd E:\dsh\wechat-tool
node dev\build.mjs      # 构建 client.js
npm test                # 10 个套件
node dev\release-check.mjs   # 只有发版才需要
```

`npm test` 现在包含：

| 套件 | 管什么 |
|---|---|
| `smoke.cjs` | 解析 / 渲染 / 体检 / 文风 / 动效 / 标题装饰 + **vendor 绑定守卫** |
| `test_dom.cjs` | 真 DOMParser 下的清洗器（jsdom） |
| `test_bundle.cjs` | **跑构建产物里的 vendor 沙箱**，验证模块暴露 + 真实渲染路径 |
| `test_heading.cjs` | 7 配方 × 3 级别、令牌、零回归、CSS 预设 |
| `test_heading_panel.cjs` | 面板生成的配置结构（77 组合） |
| `test_heading_svg.cjs` | 自定义 SVG 装饰、JSON 往返、缩略图 |
| `test_palette.cjs` / `test_storage.cjs` / `test_turn_aggregate.cjs` / `test_motion.cjs` | 配色 / 存储 / 对话聚合 / 动效归一化 |

## 新增 vendor 模块时（最容易出问题的地方）

1. 在 `dev/build.mjs` 的 `VENDOR` 列表里加文件名
2. 在 `src/shell.js` 的 vendor 沙箱里加两行：
   ```js
   const WeXxx = window.WeXxx     // 绑定
   ...
   xxx: WeXxx,                     // 暴露
   ```
3. 跑 `npm test`——`test_bundle.cjs` 会检查：
   - 7 个模块是否都暴露
   - `shell.js` 里 `vendor.xxx` 的每个成员是否真实存在
   - 用 bundle 里的 render 渲染一次标题装饰，确认没回落

## 改动 UI / 面板时

单元测试覆盖不到「点了没反应」，必须人工过一遍：

```
☐ 面板能打开、能关闭
☐ 每个可点的控件点一下，预览/正文有对应变化
☐ 关掉重开，状态是否合理（不该丢的关键状态）
☐ 窄窗口（拖到 700px 宽）不溢出
```

## 改动解析 / 渲染时

```
☐ npm test 全绿
☐ 打开 promo.html 或插入一篇旧稿，看真实预览（不是只看测试字符串）
☐ 复制到公众号后粘一次，确认样式没丢
```

## 发版前

```powershell
node dev\release-check.mjs   # 版本一致 / CHANGELOG 小节 / 工作区干净 / 版本未发布
git tag vX.Y.Z && git push origin main --tags
```

## 面板（React UI）也能截图自检

dev/make_panel_harness.py 会生成一个自检页：用 React 18 UMD 把真正的 Workbench 挂起来
（宿主桩提供 slots / locale / layout / fetch），可以直接点按钮、截图。

`powershell
python dev\make_panel_harness.py       # 输出 E:\dsh\_probe\panel-harness\index.html
`

注意两点：

- 页面里的所有脚本必须**内联**：这个浏览通道不加载 file:// 的子资源（<script src> 会被忽略）。
- 宿主桩的 slots.inject(name, cb) 必须真的调用 cb，否则插件永远不注册（会显示「没有注册 main 槽位」）。

截图里目前能覆盖：工具栏、元素库、标题面板（缩略图 / 选择器 / 滑杆 / 实时预览）、
底部状态栏（字数 / 体积 / 体检 / AI 腔）。
