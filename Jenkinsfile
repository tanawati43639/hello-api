pipeline {
  agent any

  environment {
    GHCR_REPO = 'ghcr.io/tanawati43639/hello-api'
    TAG       = "${env.BUILD_NUMBER}-${env.GIT_COMMIT.take(7)}"
  }

  stages {

    stage('Build image') {
      steps {
        dir('app') {
          sh "docker build -t ${GHCR_REPO}:${TAG} ."
        }
      }
    }

    stage('Push to GHCR') {
      steps {
        withCredentials([string(credentialsId: 'ghcr-token', variable: 'GH_TOKEN')]) {
          sh "echo \$GH_TOKEN | docker login ghcr.io -u tanawati43639 --password-stdin"
        }
        sh "docker push ${GHCR_REPO}:${TAG}"
      }
    }

    stage('Update manifest (dev)') {
      // Jenkins แค่แก้ tag ใน git -> ArgoCD เห็น commit แล้ว sync ให้เอง
      // Jenkins ไม่ได้ kubectl apply ตรงเข้า cluster เลย (นี่คือหัวใจของ GitOps)
      steps {
        withCredentials([usernamePassword(credentialsId: 'github-creds', usernameVariable: 'GIT_USER', passwordVariable: 'GIT_PASS')]) {
          sh """
            git checkout main
            git pull --rebase https://\$GIT_USER:\$GIT_PASS@github.com/tanawati43639/hello-api.git main
          """
        }
        dir('k8s/overlays/dev') {
          sh "sed -i 's|newTag:.*|newTag: ${TAG}|' kustomization.yaml"
        }
        withCredentials([usernamePassword(credentialsId: 'github-creds', usernameVariable: 'GIT_USER', passwordVariable: 'GIT_PASS')]) {
          sh """
            git config user.email "jenkins@ci.local"
            git config user.name  "jenkins"
            git commit -am "ci: deploy ${TAG} to dev"
            git push https://\$GIT_USER:\$GIT_PASS@github.com/tanawati43639/hello-api.git main
          """
        }
      }
    }
  }
}
