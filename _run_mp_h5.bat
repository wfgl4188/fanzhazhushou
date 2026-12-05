title MiniProgram-H5(5173)
cd /d "C:\Users\fgl\Desktop\暑期teamwork\fanzhazhushou-main\fanzhazhushou-main\反诈助手"
REM 用 H5 模式预览小程序（无需微信开发者工具），浏览器打开 http://localhost:5173/#/pages/index/index
set PATH=C:\Users\fgl\.workbuddy\binaries\node\versions\22.22.2-3;%PATH%
start "" http://localhost:5173/#/pages/index/index
npm exec -- uni -p h5
