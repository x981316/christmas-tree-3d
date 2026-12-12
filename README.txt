鎏金星河 · 圣夜织梦 — 3D 粒子圣诞树源码包
==================================================

包含文件：
1. index.html              核心 WebGL2 3D 粒子圣诞树场景代码（约 84 万颗粒子 + 1.5x 超采样着色器）
2. render_master.py        1080p 60fps 逐帧渲染与音画封装脚本
3. audio/mix_final_v10.wav 18 秒踩点 BGM 音轨（Snigellin - Sakura Tears）

一、直接看效果（无需任何环境）
- 如果只是想发给朋友在浏览器看，请直接发送同目录的 share_playable.html（已内置动画循环与音乐）。

二、自己修改代码并重新渲染 MP4 视频
1. 环境要求：
   - Python 3.10+
   - pip install playwright
   - playwright install chromium（或本机已安装 Google Chrome）
   - FFmpeg（已加入系统 PATH）
2. 运行渲染命令（输出 1920x1080 60fps CRF 12 母带视频）：
   python render_master.py index.html out/final.mp4 --size 1920x1080 --fps 60 --duration 18 --audio audio/mix_final_v10.wav --crf 12
