# hello-api — Jenkins + ArgoCD + Azure AKS starter

ตัวอย่างโปรเจกต์ FastAPI ง่ายๆ ที่ deploy ด้วย GitOps:
**Jenkins build image + bump tag ใน git → ArgoCD เห็น git เปลี่ยน → sync เข้า AKS เอง**

## ภาพรวมการไหล

```
 code push ─► Jenkins ─► build image ─► push ACR ─► แก้ tag ใน git (commit)
                                                           │
                                                           ▼
                                        ArgoCD เฝ้าดู repo ─► sync ─► AKS
```

จุดสำคัญ: **Jenkins ไม่ได้ `kubectl apply` เข้า cluster ตรงๆ** มันแค่แก้ไฟล์ใน git
ส่วนการนำขึ้น cluster เป็นหน้าที่ ArgoCD ล้วนๆ — git คือ "แหล่งความจริงเดียว" (single source of truth)

## โครงไฟล์

```
hello-api/
├── app/                    # โค้ด FastAPI + Dockerfile
│   ├── main.py
│   ├── config.py           # อ่าน env (dev=.env / prod=ConfigMap)
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── .dockerignore       # กัน .env หลุดเข้า image
│   ├── .env.example        # template (commit ได้)
│   └── .gitignore
├── Jenkinsfile             # CI: build + push + bump tag
├── k8s/
│   ├── base/               # manifest กลาง
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── config.env      # ค่า config (ไม่ลับ)
│   │   └── kustomization.yaml
│   └── overlays/           # ความต่างต่อ env
│       ├── dev/
│       └── prod/
└── argocd/                 # ArgoCD Application (ชี้ว่าให้ sync path ไหน)
    ├── application-dev.yaml
    └── application-prod.yaml
```

## ค่าที่ต้องแก้ก่อนใช้

- `youracr.azurecr.io/hello-api` → ACR ของคุณ (ใน Jenkinsfile + overlays ทั้งสอง)
- `https://gitlab.com/yourorg/hello-api.git` → repo ของคุณ (ใน argocd/*)

## ติดตั้งครั้งแรก (one-time)

1. ลง ArgoCD บน AKS ให้เรียบร้อย
2. ลงทะเบียน Application ให้ ArgoCD เฝ้าดู repo นี้:
   ```bash
   kubectl apply -f argocd/application-dev.yaml
   kubectl apply -f argocd/application-prod.yaml
   ```
3. ตั้ง credential ใน Jenkins: สิทธิ์ push ACR + สิทธิ์ push git

## รันบนเครื่องตัวเอง (dev)

```bash
cd app
cp .env.example .env        # ใส่ค่าที่ต้องการ
pip install -r requirements.txt
uvicorn main:app --reload
# เปิด http://localhost:8000/health
```

## deploy

- **dev**: push โค้ดขึ้น main → Jenkins ทำงาน → ArgoCD sync อัตโนมัติ
- **prod**: เลื่อน image ไป prod แล้วกด Sync เองใน ArgoCD UI (ด่าน gate)

## หมายเหตุ

- ค่า **secret** (เช่น DB password) ไม่ได้อยู่ในนี้ — ใช้ Azure Key Vault + Secret Store CSI Driver
  แล้ว mount เข้า pod อย่าเก็บ secret ใน git หรือ ConfigMap
- ยังไม่มี `ingress.yaml` — ตอนนี้เข้าถึง API ผ่าน `kubectl port-forward` ก่อนได้
  พอจะเปิดให้คนนอกเรียก ค่อยเพิ่ม Ingress ทีหลัง
