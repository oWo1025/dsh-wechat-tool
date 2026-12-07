# -*- coding: utf-8 -*-
"""生成「插件面板」自检页：用 React 18 UMD 把 Workbench 真挂起来，可截图核验 UI。"""
import io
import os
import shutil
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOT = r"E:\dsh\wechat-tool"
OUT = r"E:\dsh\_probe\panel-harness"
os.makedirs(OUT, exist_ok=True)

# 1. 拷 React UMD 与 client.js
for src, dst in [
    (os.path.join(ROOT, "node_modules", "react", "umd", "react.development.js"), "react.development.js"),
    (os.path.join(ROOT, "node_modules", "react-dom", "umd", "react-dom.development.js"), "react-dom.development.js"),
]:
    shutil.copyfile(src, os.path.join(OUT, dst))
shutil.copyfile(os.path.join(ROOT, "client.js"), os.path.join(OUT, "client.js"))
print("已拷贝 React UMD + client.js")

# 2. 宿主桩：模块加载器 / 插槽 / 语言 / 布局 / fetch / localStorage
STUB = r"""
(function () {
  // file:// 下 localStorage 可能受限，先兜底
  try { window.localStorage.getItem('__probe__') } catch (e) {
    const mem = new Map()
    Object.defineProperty(window, 'localStorage', { configurable: true, value: {
      getItem: (k) => (mem.has(k) ? mem.get(k) : null),
      setItem: (k, v) => mem.set(k, String(v)),
      removeItem: (k) => mem.delete(k),
      clear: () => mem.clear(),
      key: (i) => Array.from(mem.keys())[i] || null,
      get length() { return mem.size },
    } })
  }

  // 宿主 fetch：全部返回空数据，面板会自己走本地兜底
  const realFetch = window.fetch
  window.fetch = function (url, init) {
    const u = String(url || '')
    // 返回体要和宿主 index.js 完全一致，否则面板会显示 undefined（踩过一次）
    const body = u.indexOf('/state') > -1
      ? { ok: true, value: { value: null } }
      : u.indexOf('/images/open') > -1
        ? { ok: true, value: { dir: 'C:/Users/demo/.dsh/wechat-typeset/images' } }
        : u.indexOf('/images') > -1
          ? { ok: true, value: { dir: 'C:/Users/demo/.dsh/wechat-typeset/images', total: 0, items: [] } }
          : { ok: true }
    return Promise.resolve({ ok: true, status: 200, json: () => Promise.resolve(body), text: () => Promise.resolve('') })
  }

  window.__registry = []
  window.__dicts = {}
  window.__ctx = null

  window.__ModuleLoader__ = {
    load(def) {
      let mod
      try {
        mod = def.factory((name) => {
        if (name === 'react') return window.React
        if (name === 'react-dom') return window.ReactDOM
        if (name === 'react/jsx-runtime') return window.React
        return {}
        })
      } catch (e) {
        document.getElementById('status').textContent = 'factory 抛错: ' + e.message
        console.error(e)
        return
      }
      window.__mod = mod

      const ctx = {
        effect(fn) { try { const r = fn(); if (typeof r === 'function') r() } catch (e) { console.error('[harness] effect 失败', e) } },
        locale: { register(ns, dict) { window.__dicts[ns] = dict; return () => {} }, t: (k) => k },
        slots: {
          register(options, render) { window.__registry.push({ options, render }); return () => {} },
          // 宿主语义：插槽就绪后回调；这里直接当作已就绪
          inject(name, cb) { const r = typeof cb === 'function' ? cb() : null; return typeof r === 'function' ? r : () => {} },
          entries(name) { return window.__registry.filter((r) => r.options && r.options.name === name) },
        },
        layout: { selectPanel() {}, closePanel() {} },
      }
      window.__ctx = ctx
      try {
        mod.apply(ctx)
      } catch (e) {
        document.getElementById('status').textContent = 'apply 失败: ' + e.message
        console.error(e)
      }

      const main = window.__registry.find((r) => r.options && r.options.name === 'main')
      const el = document.getElementById('root')
      if (!main) {
        document.getElementById('status').textContent = '没有注册 main 槽位'
        return
      }
      const t = (key) => (window.__dicts['dsh-wechat-tool'] && window.__dicts['dsh-wechat-tool'][key]) || key
      const node = window.React.createElement(main.render, { t, size: 16, close: () => {} })
      window.ReactDOM.createRoot(el).render(node)
      document.getElementById('status').textContent = 'panel mounted · slots=' + window.__registry.length
    },
  }
})()
"""
open(os.path.join(OUT, "host-stub.js"), "w", encoding="utf-8", newline="\n").write(STUB)

PAGE = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>公众号助手 · 面板自检</title>
<style>
  html,body{margin:0;height:100%;background:#eef0f4;font:14px/1.6 -apple-system,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif}
  #bar{height:34px;display:flex;align-items:center;gap:10px;padding:0 14px;background:#fff;border-bottom:1px solid #e3e6ec;font-size:12px;color:#667085}
  #stage{height:calc(100% - 34px);background:#fff;overflow:auto}
  #root{height:100%}
</style></head>
<body>
<div id="bar"><b style="color:#1f2328">公众号助手 · 面板自检</b><span id="status">loading…</span></div>
<script>window.__errs=[];window.onerror=function(m,src,l,c){(window.__errs=window.__errs||[]).push(m+" @"+(l||"?")+":"+(c||"?"));var s=document.getElementById("status");if(s)s.textContent="ERR: "+m};</script>
<div id="stage"><div id="root"></div></div>
<script>__REACT__</script>
<script>__REACT_DOM__</script>
<script>__STUB__</script>
<script>__CLIENT__</script>
<script>
  // apply 是同步的；如果 React 渲染出问题，把错误显示到状态栏
  window.addEventListener('error', (e) => {
    const s = document.getElementById('status')
    if (s) s.textContent = 'ERROR: ' + e.message
  })
</script>
</body></html>
"""
# 这个浏览通道不加载本地子资源（file:// 下的 <script src> 会被忽略），所以全部内联
react_src = open(os.path.join(ROOT, "node_modules", "react", "umd", "react.development.js"), encoding="utf-8").read()
react_dom_src = open(os.path.join(ROOT, "node_modules", "react-dom", "umd", "react-dom.development.js"), encoding="utf-8").read()
client_src = open(os.path.join(ROOT, "client.js"), encoding="utf-8").read()
page = (PAGE.replace("__REACT__", react_src)
            .replace("__REACT_DOM__", react_dom_src)
            .replace("__STUB__", STUB)
            .replace("__CLIENT__", client_src))
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n").write(page)
print("panel-harness/index.html 已生成")
