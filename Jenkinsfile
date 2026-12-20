pipeline {
    agent {
        docker {
            image 'python:3.13-slim'
            args '-u root:root'
            reuseNode true
        }
    }

    parameters {
        string(
            name: 'BOOKING_BASE_URL',
            defaultValue: 'https://restful-booker.herokuapp.com',
            description: 'Базовый URL тестируемого API'
        )
        string(
            name: 'CREDENTIALS_ID',
            defaultValue: 'booker-api-credentials',
            description: 'ID credentials в Jenkins (usernamePassword) для доступа к API'
        )
    }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '20', artifactNumToKeepStr: '20'))
        disableConcurrentBuilds()
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install dependencies') {
            steps {
                sh 'python -m pip install --upgrade pip'
                sh 'pip install -r booker_api_tests/requirements.txt'
            }
        }

        stage('Prepare .env') {
            steps {
                withCredentials([usernamePassword(
                    credentialsId: "${params.CREDENTIALS_ID}",
                    usernameVariable: 'BOOKING_USERNAME',
                    passwordVariable: 'BOOKING_PASSWORD'
                )]) {
                    sh '''
                        printf 'BOOKING_BASE_URL=%s\nBOOKING_USERNAME=%s\nBOOKING_PASSWORD=%s\n' \
                            "$BOOKING_BASE_URL" "$BOOKING_USERNAME" "$BOOKING_PASSWORD" \
                            > booker_api_tests/.env
                    '''
                }
            }
        }

        stage('Run tests') {
            steps {
                sh 'python -m pytest --clean-alluredir'
            }
        }
    }

    post {
        always {
            allure includeProperties: false, jdk: '', results: [[path: 'allure-results']]
            archiveArtifacts artifacts: 'allure-results/**', allowEmptyArchive: true
        }
        failure {
            echo 'Тесты упали — смотри отчёт Allure в разделе сборки.'
        }
    }
}
