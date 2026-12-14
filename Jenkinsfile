pipeline {
  agent any
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Test') { steps { sh 'python -m pip install -r requirements.txt && pytest' } }
    stage('Build Image') { steps { sh 'docker build -t sample-app:${BUILD_NUMBER} .' } }
  }
  post {
    success { notifyPlatform('success') }
    failure { notifyPlatform('failed') }
  }
}
def notifyPlatform(String status) {
  withCredentials([string(credentialsId: 'devops-webhook-secret', variable: 'WEBHOOK_SECRET')]) {
    sh """
      curl -fsS -X POST '${env.DEVOPS_PLATFORM_URL}/api/v1/events/pipeline' \
        -H 'Content-Type: application/json' \
        -H "X-Webhook-Secret: ${WEBHOOK_SECRET}" \
        -d '{"pipeline_id":"${env.BUILD_TAG}","repository":"${env.JOB_NAME}","status":"${status}","stage":"jenkins","logs":"See Jenkins console output"}' || true
    """
  }
}
