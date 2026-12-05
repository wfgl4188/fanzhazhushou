# -*- coding: utf-8 -*-
import io, os, sys
import uvicorn
from fastapi import FastAPI, Request
app = FastAPI()

@app.post("/t")
async def t(req: Request):
    body = await req.json()
    buf = io.StringIO()
    try:
        if body.get("mode") == "infer":
            import io as _io, os as _os
            with open(r"C:\Users\fgl\AppData\Roaming\Tencent\Marvis\User\oAN1i2TWdWlrEyj6XKy6BrOFqNwY\workspace\conv_3ea5a1ccabe24cf99da9c3b19fdfe0fc\temp\diag_env.log", "w", encoding="utf-8") as _f:
                _f.write("--- PATH ---\n" + _os.environ.get("PATH", "") + "\n--- sys.path ---\n" + "\n".join(repr(p) for p in sys.path))
            import importlib.util
            T = r"C:\Users\fgl\Desktop\暑期teamwork\图片篡改检测模型T3"
            spec = importlib.util.spec_from_file_location("infer_t3", os.path.join(T, "infer.py"))
            m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(m)
            det = m.ImageTamperDetector()
            r = det.detect(r"C:\Users\fgl\Desktop\暑期teamwork\图片篡改检测模型T3\samples\normal_ali_001.jpg")
            return {"ok": "infer", "risk_level": r.get("risk_level"), "score": r.get("score")}
        import torch
        return {"ok": torch.__version__}
    except Exception as e:
        import traceback
        traceback.print_exc(file=buf)
        return {"fail": type(e).__name__, "msg": str(e)[:300], "tb": buf.getvalue()[-1500:]}

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8106)
