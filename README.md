# [Hyungseok Song](https://hyungseok-song.github.io/)

## CV와 홈페이지 업데이트

1. Overleaf에서 수정했다면 로컬 CV 저장소에서 먼저 `git pull --ff-only`를 실행합니다.
2. `~/Documents/latex/cv/main.tex`에서 경력, 연구 관심사, 논문, 학력, 수상, 프로젝트, 강의 이력을 수정합니다. 기존 항목의 LaTeX 형식을 유지합니다. 현재 소속은 첫 번째 경력에서 가져옵니다. 소개 문단과 웹 전용 링크는 `template.html`에서 수정합니다.
3. 이 저장소에서 아래 명령을 실행합니다. Python 3.9 이상과 pdfLaTeX가 필요합니다. 다른 경로에서는 환경 변수 `CV_DIR`을 지정합니다.

```sh
python3 build.py
open index.html CV_Hyungseok.pdf
./publish.sh "Update publications"
```

빌드하면 로컬 날짜로 원본의 `\lastupdated`와 홈페이지, PDF를 갱신합니다. 공개 PDF에서 개인 휴대전화 번호만 제외합니다. 추천인 정보는 CV 원본을 그대로 반영합니다. 원본과 생성된 파일의 차이를 확인한 뒤 게시하세요. `index.html`과 PDF는 매번 다시 생성됩니다.

게시 명령은 다시 빌드한 뒤 CV 원본과 클래스 파일을 Overleaf에, 웹 파일과 공개 PDF 및 관리 스크립트를 GitHub에 순서대로 커밋하고 푸시합니다. 두 서버 중 하나에서 실패하면 각 저장소의 `git status`를 확인하고 원인을 해결한 뒤 다시 실행합니다. Google Sites는 변경하지 않습니다.
