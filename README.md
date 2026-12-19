# [Hyungseok Song](https://hyungseok-song.github.io/)

[홈페이지](https://hyungseok-song.github.io/)와 [공개 CV](https://hyungseok-song.github.io/CV_Hyungseok.pdf)는 별도 Overleaf Git 저장소의 LaTeX 원본에서 생성합니다.

[관리 지침](GUIDELINES.md)에 글자 크기, 간격, 구분선, 콘텐츠 동기화와 게시 원칙을 기록합니다. [AGENTS.md](AGENTS.md)는 편집할 때 이 지침을 참조합니다.

## 새 컴퓨터에서 설정하기

홈페이지 열람과 CSS 수정에는 공개 저장소만 있으면 됩니다. HTML을 다시 생성하려면 Python 3.9 이상과 `main.tex`, `resume.cls`가 있는 CV 원본이 필요합니다. PDF 빌드에는 pdfLaTeX가 필요합니다.

두 저장소를 같은 상위 폴더에 두고 CV 저장소 이름을 `cv`로 지정하면 별도 설정 없이 동작합니다. 다른 위치를 사용한다면 홈페이지 저장소에서 아래 명령의 경로를 실제 CV 폴더로 바꿔 실행합니다.

```sh
git config --local homepage.cvDir "/path/to/cv"
python3 build.py --print-cv-dir
```

스크립트는 환경 변수 `CV_DIR`, 이 저장소의 Git 로컬 설정 `homepage.cvDir`, 기본값 `../cv` 순서로 위치를 찾습니다. 상대 경로는 홈페이지 저장소 기준입니다. 로컬 설정은 커밋에 포함되지 않습니다.

## 편집과 검증

Overleaf에서 수정했다면 로컬 변경 사항을 확인한 뒤 CV 저장소에서 `git pull --ff-only`로 최신 원본을 받습니다. 경력과 논문 등 공통 내용은 기존 LaTeX 형식에 맞춰 `main.tex`에서 수정합니다. 첫 번째 경력이 현재 소속으로 표시됩니다. 웹 전용 소개와 링크는 `template.html`에서 수정합니다.

| 변경 범위 | 홈페이지 저장소에서 실행할 명령 |
| --- | --- |
| 디자인만 변경 | `style.css` 수정 후 브라우저에서 확인 |
| 웹 템플릿이나 HTML 생성 방식 변경 | `python3 build.py --html-only` |
| 공통 내용 및 PDF 변경 | `python3 build.py` |

전체 빌드는 로컬 날짜로 원본의 `\lastupdated`와 홈페이지, PDF를 갱신합니다. 공개 PDF에서는 개인 휴대전화 번호를 제외하고 추천인 정보는 원본대로 유지합니다. 생성된 `index.html`과 `CV_Hyungseok.pdf`는 직접 편집하지 않습니다.

## 게시

홈페이지에만 해당하는 변경은 해당 파일만 GitHub에 커밋하고 푸시합니다. 두 저장소에 공통 내용을 게시할 때는 각각의 변경 내역과 결과물을 확인한 뒤 아래 명령을 실행합니다.

```sh
./publish.sh "Update publications"
```

이 명령은 다시 빌드한 후 지정된 파일을 커밋하고 Overleaf와 GitHub의 `main` 브랜치에 차례로 푸시합니다. 한쪽에서 실패하면 각 저장소의 `git status`를 확인하고 원인을 해결한 뒤 다시 실행합니다.
