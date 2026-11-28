pipeline {
    agent any

    tools {
        // Matches your configured Jenkins Maven tool name
        maven 'mavenversion3'
    }

    environment {
        PYTHON_EXE = 'C:\\Users\\DELL\\AppData\\Local\\Python\\pythoncore-3.14-64\\python.exe'
        DEPLOY_ENV = 'staging'
        DEPLOY_DIR = "${WORKSPACE}\\deployed_app"
        SMOKE_PORT = '5055'
    }

    stages {
        stage('1. Checkout Code') {
            steps {
                git branch: 'main', url: 'https://github.com/pavan4646/python-jenkins.git'
            }
        }

        stage('2. Check Tools (Python & Maven)') {
            steps {
                bat "\"${PYTHON_EXE}\" --version"
                bat 'mvn -version'
            }
        }

        stage('3. Maven Build & Package') {
            steps {
                bat 'mvn clean package'
            }
        }

        stage('4. Python Syntax Check') {
            steps {
                bat "\"${PYTHON_EXE}\" -m py_compile app.py test_app.py run_tests.py deploy.py"
            }
        }

        stage('5. Automated Unit & API Tests') {
            steps {
                bat "\"${PYTHON_EXE}\" run_tests.py"
            }
        }

        stage('6. Deploy & Smoke Test') {
            steps {
                bat "\"${PYTHON_EXE}\" deploy.py"
            }
        }
    }

    post {
        always {
            junit 'test-results.xml'
            archiveArtifacts artifacts: 'target/dist/**, deployed_app/**, test-results.xml', allowEmptyArchive: true
        }
        success {
            echo "SUCCESS: Build #${env.BUILD_NUMBER} built with Maven, tested with Python, and deployed!"
        }
        failure {
            echo "FAILED: Build #${env.BUILD_NUMBER} failed. Check Console Output."
        }
    }
}
