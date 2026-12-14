/* OMSimulator is built and tested in GitHub Actions (.github/workflows). The
 * Jenkinsfile only publishes what those workflows built, with the credentials
 * that Jenkins holds: for master, maintenance/* and tags, the packages to
 * build.openmodelica.org/omsimulator/nightly and the documentation to
 * openmodelica.org. Pull requests do nothing here. The pip package goes to
 * PyPI with .github/workflows/pypi-release.yml.
 */
pipeline {
  agent none
  options {
    buildDiscarder(logRotator(numToKeepStr: "100", artifactNumToKeepStr: "5"))
  }
  stages {
    stage('upload') {
      when {
        expression { return shouldWeUpload() }
        beforeAgent true
      }
      parallel {

        stage('upload-doc') {
          agent {
            docker {
              image 'docker.openmodelica.org/build-deps:ubuntu-24.04-omsimulator'
              label 'linux'
              alwaysPull true
            }
          }
          steps {
            fetchGitHubArtifacts(['doc'])
            sh 'rm -rf install/share/doc && mkdir -p install/share/doc && unzip -q OMSimulator-doc-*.zip -d install/share/doc'
            sh "test ! -z '${env.GIT_BRANCH}'"
            sh "test ! '${env.GIT_BRANCH}' = 'null'"
            sshPublisher (
              publishers: [
                sshPublisherDesc(
                  configName: 'OMSimulator-doc',
                  transfers: [
                    sshTransfer(execCommand: "rm -rf .tmp/${env.GIT_BRANCH}"),
                    sshTransfer(
                      execCommand: "test ! -z '${env.GIT_BRANCH}' && rm -rf '/var/www/openmodelica.org-documentation/OMSimulator/${env.GIT_BRANCH}' && mkdir -p `dirname '/var/www/openmodelica.org-documentation/OMSimulator/.tmp/${env.GIT_BRANCH}'` && mv '/var/www/openmodelica.org-documentation/OMSimulator/.tmp/${env.GIT_BRANCH}' '/var/www/openmodelica.org-documentation/OMSimulator/${env.GIT_BRANCH}'",
                      remoteDirectory: ".tmp/${env.GIT_BRANCH}",
                      removePrefix: "install/share/doc",
                      sourceFiles: 'install/share/doc/**')
                  ]
                )
              ]
            )
          }
        }

        stage('upload-artifacts') {
          agent {
            docker {
              image 'docker.openmodelica.org/build-deps:ubuntu-24.04-omsimulator'
              label 'linux'
              alwaysPull true
            }
          }
          steps {
            // The names of the GitHub artifacts are the directories on the server.
            fetchGitHubArtifacts(['linux-amd64', 'linux-jammy-amd64', 'mingw-ucrt64', 'win-msvc64', 'osx'])
            sh "ls -l OMSimulator-*"
            sshPublisher (
              publishers: [
                sshPublisherDesc(
                  configName: 'OMSimulator',
                  transfers: [
                    sshTransfer(
                      remoteDirectory: "nightly/linux-amd64/",
                      sourceFiles: 'OMSimulator-linux-amd64-*.tar.gz'),
                    sshTransfer(
                      remoteDirectory: "nightly/linux-jammy-amd64/",
                      sourceFiles: 'OMSimulator-linux-jammy-amd64-*.tar.gz'),
                    sshTransfer(
                      remoteDirectory: "nightly/win-mingw-ucrt64/",
                      sourceFiles: 'OMSimulator-mingw-ucrt64-*.zip'),
                    sshTransfer(
                      remoteDirectory: "nightly/win-msvc64/",
                      sourceFiles: 'OMSimulator-win64-*.zip'),
                    sshTransfer(
                      remoteDirectory: "nightly/osx/",
                      sourceFiles: 'OMSimulator-osx-*.zip')
                  ]
                )
              ]
            )
          }
        }
      }
    }

  }
}

/* Download artifacts of the GitHub Actions push runs of this commit into the
 * workspace. Waits until the runs of the workflows that make them have
 * finished.
 */
void fetchGitHubArtifacts(List names) {
  writeFile file: 'fetch-github-artifacts.py', text: fetchGitHubArtifactsScript()
  withCredentials([string(credentialsId: 'OMSimulator-github-actions-read', variable: 'GITHUB_TOKEN')]) {
    withEnv(["OMS_ARTIFACTS=${names.join(' ')}", "OMS_COMMIT=${env.GIT_COMMIT}"]) {
      sh 'python3 fetch-github-artifacts.py'
    }
  }
}

// Runs in the build-deps image, which has no GitHub CLI.
String fetchGitHubArtifactsScript() {
  return '''
import io, json, os, sys, time, urllib.error, urllib.request, zipfile

API = "https://api.github.com/repos/OpenModelica/OMSimulator"
# The workflow that makes each artifact.
WORKFLOWS = {
  "linux-amd64": "linux.yml",
  "linux-jammy-amd64": "linux.yml",
  "doc": "linux.yml",
  "mingw-ucrt64": "windows.yml",
  "win-msvc64": "windows.yml",
  "osx": "macos.yml",
}
TIMEOUT = 3 * 60 * 60
token = os.environ["GITHUB_TOKEN"]

def request(url):
  return urllib.request.Request(url, headers={
    "Accept": "application/vnd.github+json",
    "Authorization": "Bearer " + token,
    "X-GitHub-Api-Version": "2022-11-28"})

def api(path):
  with urllib.request.urlopen(request(API + path), timeout=60) as response:
    return json.load(response)

class NoRedirect(urllib.request.HTTPRedirectHandler):
  def redirect_request(self, *args, **kwargs):
    return None

def download(url):
  # The API redirects to a signed URL, which must not get the token.
  try:
    urllib.request.build_opener(NoRedirect).open(request(url), timeout=60)
    sys.exit("No redirect for " + url)
  except urllib.error.HTTPError as error:
    if error.code not in (301, 302, 303, 307, 308):
      raise
    location = error.headers["Location"]
  with urllib.request.urlopen(location, timeout=600) as response:
    return response.read()

sha = os.environ["OMS_COMMIT"]
event = "push"

def finished_run(workflow):
  deadline = time.time() + TIMEOUT
  while True:
    runs = api("/actions/workflows/%s/runs?head_sha=%s&event=%s&per_page=50" % (workflow, sha, event))["workflow_runs"]
    if runs and all(run["status"] == "completed" for run in runs):
      run = max(runs, key=lambda run: run["created_at"])
      print("%s: %s, %s" % (workflow, run["html_url"], run["conclusion"]), flush=True)
      return run
    if time.time() > deadline:
      sys.exit("No finished %s run of %s for %s after %d s" % (event, workflow, sha, TIMEOUT))
    print("Waiting for the %s runs of %s for %s" % (event, workflow, sha), flush=True)
    time.sleep(60)

runs = {}
for name in os.environ["OMS_ARTIFACTS"].split():
  workflow = WORKFLOWS[name]
  if workflow not in runs:
    runs[workflow] = finished_run(workflow)
  run = runs[workflow]
  artifacts = api("/actions/runs/%d/artifacts?name=%s" % (run["id"], name))["artifacts"]
  if not artifacts:
    sys.exit("%s has no artifact %s (%s)" % (run["html_url"], name, run["conclusion"]))
  archive = zipfile.ZipFile(io.BytesIO(download(artifacts[0]["archive_download_url"])))
  archive.extractall(".")
  print("%s: %s" % (name, ", ".join(archive.namelist())), flush=True)
'''
}

def isPR() {
  return env.CHANGE_ID ? true : false
}

// The GitHub workflows run on pushes to these branches and on tags.
def shouldWeUpload() {
  return !isPR() && (env.TAG_NAME || env.BRANCH_NAME == 'master' || env.BRANCH_NAME?.startsWith('maintenance/'))
}
