# 前端交互 5 态与框架检查清单

## 1. 必检 5 态
- [ ] **Loading**：数据拉取时展示骨架屏或加载指示器；刷新旧数据时尽量保留已有内容并轻提示，避免整屏闪烁白屏。
- [ ] **Empty**：空列表区分“首次无数据（引导创建）”与“筛选条件无匹配（提供一键重置筛选）”。
- [ ] **Error**：网络错误 / 4xx / 5xx 明确提示人话原因并提供重试入口，且可恢复到正常状态。
- [ ] **Submitting**：表单提交按钮进入 loading/disabled 防重复点击；支持 `Enter` 提交与 `Esc` 关闭弹窗。
- [ ] **Dirty / Unsaved**：复杂编辑表单未保存离开前有提示，避免用户辛苦填完误关丢数据。

## 2. 响应式与无障碍（A11y）
- [ ] 桌面宽屏（1440px）与窄屏（375px / 768px）均无意外横向溢出。
- [ ] 可点击区域使用原生 `<button>` 或 `<a href>`，不用裸 `<div>` 绑 `onClick` 导致键盘无法聚焦。
- [ ] 图标按钮补全 `aria-label` 或清晰 `title`；表单控件正确关联 `<label>`。
- [ ] 表格长内容做截断（`truncate`）或横向滚动容器包裹，不撑爆整页布局。

## 3. React / Next.js / Vue 3 常见性能与逻辑坑
- **React / Next.js**：
  - 避免在组件渲染体里创建新对象/函数传给深层 `useEffect` 依赖导致死循环请求；
  - 消除串行请求瀑布（Waterfall）：无依赖的多个接口用 `Promise.all` 并行拉取；
  - Next.js App Router 清晰区分 Server Component 与 `'use client'`，不把整页无脑标成客户端组件。
- **Vue 3**：
  - 解构 `props` 或 Pinia store 时保持响应式（用 `storeToRefs` / `toRefs`）；
  - 异步 `watch` 回调使用 `onCleanup` 取消上一次未完成请求，防竞态覆盖；
  - 大列表或高频更新对象合理使用 `shallowRef` 与 `computed` 缓存。
