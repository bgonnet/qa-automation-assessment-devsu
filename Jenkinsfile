pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        // El navegador se ejecuta sin ventana, condición adecuada para agentes CI.
        HEADLESS = 'true'
        PYTHONUNBUFFERED = '1'
    }

    // La programación queda desactivada por defecto para evitar ejecuciones
    // inesperadas al crear el job. Para habilitarla, descomentar el bloque:
    // triggers {
    //     cron('H 7 * * 1-5')
    // }

    stages {
        stage('Preparar entorno Python') {
            steps {
                script {
                    // Se crean las dependencias dentro del workspace para no
                    // modificar la instalación global de Python del agente.
                    if (isUnix()) {
                        sh 'python3 -m venv .venv'
                        sh '.venv/bin/python -m pip install -r requirements.txt'
                        sh '.venv/bin/python -m playwright install chromium'
                    } else {
                        bat 'py -3 -m venv .venv'
                        bat '.venv\\Scripts\\python.exe -m pip install -r requirements.txt'
                        bat '.venv\\Scripts\\python.exe -m playwright install chromium'
                    }
                }
            }
        }

        stage('Ejecutar pruebas E2E y API') {
            steps {
                script {
                    // Se ejecuta Pytest desde la raíz. pytest.ini ya declara
                    // e2e/tests y api/tests como ubicaciones de descubrimiento.
                    // El XML permite a Jenkins mostrar tendencias; el HTML
                    // autocontenido reúne el detalle y las evidencias QA.
                    if (isUnix()) {
                        sh '.venv/bin/python -m pytest -v --junitxml=reports/junit.xml --html=reports/reporte_ejecucion.html --self-contained-html'
                    } else {
                        bat '.venv\\Scripts\\python.exe -m pytest -v --junitxml=reports/junit.xml --html=reports/reporte_ejecucion.html --self-contained-html'
                    }
                }
            }
        }

        stage('Empaquetar entregables') {
            steps {
                script {
                    // El ZIP se crea solo cuando el stage de pruebas finalizó
                    // correctamente, para evitar empaquetar resultados fallidos
                    // como si fueran una entrega aprobada.
                    if (isUnix()) {
                        sh '.venv/bin/python package_submission.py'
                    } else {
                        bat '.venv\\Scripts\\python.exe package_submission.py'
                    }
                }
            }
        }
    }

    post {
        always {
            // Aunque una prueba falle, Jenkins conserva los resultados JUnit y
            // cualquier evidencia que se haya alcanzado a generar.
            junit testResults: 'reports/junit.xml', allowEmptyResults: true
            archiveArtifacts artifacts: 'reports/**,dist/*.zip',
                allowEmptyArchive: true,
                fingerprint: true
        }
    }
}
