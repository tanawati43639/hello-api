pipeline {
  agent any

  environment {
    ACR_NAME = 'youracr'                          // ชื่อ ACR (ไม่ต้องมี .azurecr.io)
    IMAGE    = 'youracr.azurecr.io/hello-api'     // <-- แก้เป็นของคุณ
    TAG      = "${env.BUILD_NUMBER}-${env.GIT_COMMIT.take(7)}"
  }

  stages {

    stage('Build image') {
      steps {
        dir('app') {
          sh "docker build -t ${IMAGE}:${TAG} ."
        }
      }
    }

    stage('Push to ACR') {
      steps {
        sh "az acr login --name ${ACR_NAME}"
        sh "docker push ${IMAGE}:${TAG}"
      }
    }

    stage('Update manifest (dev)') {
      // Jenkins แค่แก้ tag ใน git -> ArgoCD เห็น commit แล้ว sync ให้เอง
      // Jenkins ไม่ได้ kubectl apply ตรงเข้า cluster เลย (นี่คือหัวใจของ GitOps)
      steps {
        dir('k8s/overlays/dev') {
          sh "kustomize edit set image hello-api=${IMAGE}:${TAG}"
        }
        sh """
          git config user.email "jenkins@ci.local"
          git config user.name  "jenkins"
          git commit -am "ci: deploy ${TAG} to dev"
          git push origin main
        """
      }
    }
  }
}
