// Jenkins declarative pipeline.
//
//   Pull request (multibranch)  : quality checks + unit tests + evals + precheck + @smoke
//   Nightly (cron)              : @regression on every target
//   Manual (Build with Parameters): choose target, suite and browsers
//
// Required plugins: Pipeline, Docker Pipeline, Credentials Binding, JUnit, (optional) HTML Publisher.
// Test accounts (Manage Jenkins -> Credentials; same names as in .env.example):
//   shopdemo-user          Username with password  -> SHOPDEMO_USER_EMAIL / SHOPDEMO_USER_PASSWORD
//   toolshop-customer      Username with password  -> TOOLSHOP_CUSTOMER_EMAIL / TOOLSHOP_CUSTOMER_PASSWORD
//   toolshop-customer-name Secret text             -> TOOLSHOP_CUSTOMER_NAME (as shown in the site's user menu)
// Everything a run produces is under output/ (config/settings.json -> paths).
// Agent: any Linux node with Docker. The image is built from the repo's Dockerfile.

pipeline {
  agent {
    dockerfile {
      filename 'Dockerfile'
      args '--ipc=host'
    }
  }

  options {
    timestamps()
    timeout(time: 60, unit: 'MINUTES')
    buildDiscarder(logRotator(numToKeepStr: '30'))
    disableConcurrentBuilds()
  }

  triggers {
    cron('H 0 * * *')   // every night at 00:xx, Jenkins server time
  }

  parameters {
    choice(name: 'TARGET', choices: ['all', 'shopdemo', 'toolshop'], description: 'Application under test')
    string(name: 'TARGET_ENV', defaultValue: '', description: 'Remote target environment (config/settings.json -> environments), e.g. with-bugs. Empty: default')
    choice(name: 'SUITE', choices: ['auto', 'smoke', 'regression'], description: 'auto: smoke on PRs, regression otherwise')
    string(name: 'BROWSERS', defaultValue: 'chromium', description: 'Comma-separated: chromium,firefox,webkit')
  }

  environment {
    CI = 'true'
    npm_config_cache = "${WORKSPACE}/.npm"
    // The nightly run uses every browser; others use the browsers parameter.
    QA_BROWSERS = "${currentBuild.getBuildCauses('hudson.triggers.TimerTrigger$TimerTriggerCause') ? 'chromium,firefox,webkit' : params.BROWSERS}"
    QA_ENV = "${params.TARGET_ENV ?: ''}"
    QA_SUITE = "${params.SUITE != 'auto' ? params.SUITE : (env.CHANGE_ID ? 'smoke' : 'regression')}"
  }

  stages {
    stage('Install') {
      steps {
        sh 'npm ci'
      }
    }

    stage('Quality') {
      parallel {
        stage('TypeScript + ESLint + Prettier') {
          steps { sh 'npm run check' }
        }
        stage('Framework unit tests') {
          steps { sh 'npm run test:framework' }
        }
        stage('Scenarios') {
          // Every test has its manual scenario and the .md twins are up to date.
          steps { sh 'npm run scenarios:check' }
        }
      }
    }

    stage('Agent evals') {
      steps {
        // Mock-mode agents are deliberately flawed, so below-threshold is expected: report it without
        // breaking the build. With a real model, remove '|| true' so an agent below threshold breaks the build.
        sh 'npm run evals || true'
      }
      post {
        always { archiveArtifacts artifacts: 'output/eval-results/*.json', allowEmptyArchive: true }
      }
    }

    stage('UI tests') {
      matrix {
        axes {
          axis {
            name 'QA_TARGET'
            values 'shopdemo', 'toolshop'
          }
        }
        when {
          anyOf {
            expression { params.TARGET == 'all' }
            expression { params.TARGET == env.QA_TARGET }
          }
        }
        stages {
          stage('Environment precheck') {
            // Tests do not run while the site is down: one clear "environment problem" instead of hundreds of red tests.
            steps { sh 'python -m qa_agents.cli.precheck --target "${QA_TARGET}"' }
          }
          stage('Playwright') {
            steps {
              withCredentials([
                usernamePassword(credentialsId: 'shopdemo-user',
                                 usernameVariable: 'SHOPDEMO_USER_EMAIL', passwordVariable: 'SHOPDEMO_USER_PASSWORD'),
                usernamePassword(credentialsId: 'toolshop-customer',
                                 usernameVariable: 'TOOLSHOP_CUSTOMER_EMAIL', passwordVariable: 'TOOLSHOP_CUSTOMER_PASSWORD'),
                string(credentialsId: 'toolshop-customer-name', variable: 'TOOLSHOP_CUSTOMER_NAME'),
              ]) {
                sh 'npx playwright test --grep "@${QA_SUITE}"'
              }
            }
            post {
              // Flaky/trend report from the run archive (output/reports/runs/<target>). The archive persists in the
              // workspace between builds; with a clean workspace, fetch the previous build's archive via copyArtifacts.
              always { sh 'python -m qa_agents.cli.metrics --target "${QA_TARGET}" || true' }
            }
          }
        }
      }
    }
  }

  post {
    always {
      // JUnit: Jenkins' "Test Result" page and trend chart are fed from these files.
      junit testResults: 'output/reports/junit-*.xml', allowEmptyResults: true
      // The HTML report, screenshots and traces (npx playwright show-trace <zip>) can be downloaded.
      archiveArtifacts artifacts: 'output/playwright-report/**, output/reports/**, output/test-results/**', allowEmptyArchive: true
    }
    failure {
      // Notification: enable one for your team's channel (needs the matching Jenkins plugin).
      // emailext to: 'qa-team@company.com', subject: "UI tests failed: ${env.JOB_NAME} #${env.BUILD_NUMBER}",
      //          body: "${env.BUILD_URL}"
      // slackSend channel: '#qa-alerts', color: 'danger', message: "UI tests failed: ${env.BUILD_URL}"
      echo "UI tests failed: ${env.BUILD_URL}"
    }
  }
}
