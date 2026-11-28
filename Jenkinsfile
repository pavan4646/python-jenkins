pipeline {
    agent any

    environment {
        DEPLOY_ENV = 'staging'
        DEPLOY_DIR = "${WORKSPACE}\\deployed_app"
        SMOKE_PORT = '5055'
    }

    stages {
        stage('1. Check Python Environment') {
            steps {
                script {
                    if (isUnix()) {
                        env.PYTHON_CMD = 'python3'
                        sh "${env.PYTHON_CMD} --version"
                    } else {
                        // Works reliably on Windows even under Jenkins LocalSystem service
                        def winPython = 'C:\\Users\\DELL\\AppData\\Local\\Python\\pythoncore-3.14-64\\python.exe'
                        if (fileExists(winPython)) {
                            env.PYTHON_CMD = "\"${winPython}\""
                        } else {
                            env.PYTHON_CMD = 'py'
                        }
                        bat "${env.PYTHON_CMD} --version"
                    }
                }
            }
        }

        stage('2. Build & Syntax Check') {
            steps {
                script {
                    if (isUnix()) {
                        sh "${env.PYTHON_CMD} -m py_compile app.py test_app.py run_tests.py deploy.py"
                    } else {
                        bat "${env.PYTHON_CMD} -m py_compile app.py test_app.py run_tests.py deploy.py"
                    }
                }
            }
        }

        stage('3. Automated Unit & API Tests') {
            steps {
                script {
                    if (isUnix()) {
                        sh "${env.PYTHON_CMD} run_tests.py"
                    } else {
                        bat "${env.PYTHON_CMD} run_tests.py"
                    }
                }
            }
        }

        stage('4. Deploy & Smoke Test') {
            steps {
                script {
                    if (isUnix()) {
                        sh "${env.PYTHON_CMD} deploy.py"
                    } else {
                        bat "${env.PYTHON_CMD} deploy.py"
                    }
                }
            }
        }
    }

    post {
        always {
            archiveArtifacts artifacts: 'deployed_app/**, test-results.xml', allowEmptyArchive: true
            script {
                try {
                    junit 'test-results.xml'
                } catch (Exception e) {
                    echo "JUnit plugin not installed; test-results.xml archived instead."
                }
            }
        }
        success {
            echo "SUCCESS: Build #${env.BUILD_NUMBER} tested and deployed cleanly!"
        }
        failure {
            echo "FAILED: Build #${env.BUILD_NUMBER} failed. Check console logs above."
        }
    }
}
