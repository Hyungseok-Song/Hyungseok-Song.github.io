# Hyungseok Song

[홈페이지](https://hyungseok-song.github.io/)와 [CV](https://hyungseok-song.github.io/CV_Hyungseok.pdf)를 이 저장소에서 함께 관리합니다. Overleaf 사본은 이전 시점의 백업이며 자동 동기화되지 않습니다.

## 수정할 파일

| 파일 | 용도 |
| --- | --- |
| [cv/main.tex](cv/main.tex) | CV 본문, 경력, 학력, 프로젝트, 논문, 공개 특허 출원, 수상 기록 |
| [cv/resume.cls](cv/resume.cls) | CV 서식 |
| [template.html](template.html) | 홈페이지 소개, 연구 관심사, 대표 연구, 강의 요약과 링크 배치 |
| [build.py](build.py) | CV에서 공통 항목 추출, 프로젝트와 관련 논문 연결, 프로필 링크와 검색 메타데이터 관리, HTML 및 PDF 생성 |
| [style.css](style.css) | 화면 스타일 |

원본과 주석, 커밋 이력까지 공개됩니다. 전화번호, 비공개 메모, 인증 정보를 넣지 마세요. 생성된 `index.html`과 `CV_Hyungseok.pdf`는 빌드 결과로 관리합니다.

## 로컬 빌드

Python 3.9 이상과 pdfLaTeX를 사용합니다. TeX Live에서는 LaTeX 기본 패키지와 권장 패키지, 추가 패키지 모음이 필요합니다. 저장소 루트에서 실행하세요.

```sh
python3 build.py --html-only
python3 build.py
```

첫 명령은 기존 날짜로 HTML만 생성합니다. 두 번째는 한국 날짜로 수정일을 갱신하고 PDF와 HTML을 모두 생성합니다. 원본 위치는 항상 이 저장소의 `cv/`입니다. 이전의 `CV_DIR`과 `homepage.cvDir` 설정은 사용하지 않습니다.

## 검색 메타데이터

`build.py`의 `SITE_URL`은 canonical, Open Graph, JSON-LD가 공유합니다. JSON-LD의 직함과 회사는 화면과 동일하게 CV의 첫 경력에서 가져옵니다. Google Scholar와 GitHub 주소는 `SCHOLAR_URL`과 `GITHUB_URL`을 바꾸면 프로필 링크와 `sameAs`에 함께 반영됩니다.

[사이트맵](sitemap.xml)과 [robots.txt](robots.txt)는 빌드 시 덮어쓰지 않는 정적 파일입니다. 현재 사이트맵에는 홈페이지 대표 주소만 넣습니다. 도메인을 바꾸면 `SITE_URL`, 두 정적 파일과 CV의 홈페이지 주소를 함께 갱신하세요.

## 게시

`main`에서 변경 내역과 빌드 결과를 확인한 뒤 실행하세요.

```sh
./publish.sh "Update CV and homepage"
```

이 명령은 전체 빌드 후 지정된 파일을 한 커밋으로 묶어 `origin/main`에 푸시합니다. 관련 없는 변경은 분리해 두세요. GitHub Pages는 푸시된 결과물을 배포합니다. GitHub 웹에서 원본만 수정하면 빌드가 실행되지 않으므로 게시 명령으로 결과물도 갱신하세요.

자세한 기준은 [관리 지침](GUIDELINES.md)을 참고하세요.
