# StudyVault Tutor

PDF·문서·소스코드를 **Obsidian 학습 볼트**로 만들고, 자료에 근거한 퀴즈를 풀며 개념별 진도를 남기는 ChatGPT·Codex용 포팅입니다. 원본의 `tutor-setup`과 `tutor`를 한 스킬에 담았습니다.

## ChatGPT 웹에서 시작하기

1. ChatGPT 웹의 **Plugins → Add ZIP file**에서 `studyvault-tutor.zip`을 선택합니다. 해당 메뉴는 계정 및 워크스페이스에 따라 표시됩니다. [플러그인 ZIP 가져오기](https://help.openai.com/en/articles/20001256-plugins-in-chatgpt)
2. 채팅에 학습 자료를 첨부합니다. `@` 메뉴에서 **StudyVault Tutor**를 선택하고 다음처럼 요청합니다.

   > 이 자료로 한국어 Obsidian 학습 볼트를 만들고 진단 퀴즈를 시작해줘. 문서에서 확인할 수 있는 위치를 노트에 표시해줘.

   > 이 코드베이스로 신규 개발자 온보딩 볼트를 만들어줘. 실제 진입점부터 주요 처리 흐름을 파일과 함수 이름으로 따라가고 연습문제를 넣어줘.

3. 생성된 `StudyVault-….zip`을 내려받아 압축을 풀고, 안에 있는 `StudyVault` 폴더를 Obsidian에서 볼트로 엽니다. `00-Dashboard/Study-Map.md`가 시작점입니다.
4. 퀴즈를 풀고 최신 `progress.json`과 `Learning-Progress.md`를 보관합니다. 새 채팅에 최신 볼트 ZIP을 올리거나, 볼트의 최신 진도 JSON과 퀴즈에 쓸 노트를 함께 첨부한 뒤 “이 기록에서 약점 퀴즈 이어줘”라고 요청합니다.

ZIP을 첨부할 수 없으면 압축을 풀고 필요한 파일들을 개별 첨부하세요. 파일을 생성할 수 없는 환경에서는 파일 경로가 붙은 Markdown·JSON 본문으로 받습니다. 결과는 직접 내려받거나 복사해야 하며, ChatGPT가 학습자의 Obsidian 폴더를 자동으로 갱신하지 않습니다. [ChatGPT 파일 업로드](https://help.openai.com/en/articles/8555545-uploading-files-audio-and-videos-to-chatgpt), [Obsidian에서 볼트 열기](https://help.obsidian.md/manage-vaults)

## ZIP 업로드 메뉴가 없는 경우

ChatGPT에서 프로젝트를 만들고 **프로젝트 설정 → 지침**에 [PROJECT-INSTRUCTIONS.md](PROJECT-INSTRUCTIONS.md)의 본문을 붙여넣으세요. 프로젝트 소스에 [setup.md](skills/studyvault-tutor/references/setup.md)와 [quiz.md](skills/studyvault-tutor/references/quiz.md)를 추가한 뒤, 채팅에 학습 자료를 첨부해 같은 요청을 보내면 됩니다. 파일 첨부가 어려우면 필요한 본문을 채팅에 붙여넣을 수 있습니다. 지침만으로도 기본 볼트와 퀴즈를 요청할 수 있고, 두 참조 파일을 추가하면 원본에 가까운 작성 기준을 적용합니다. [ChatGPT 프로젝트 안내](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)

## Codex에서 시작하기

압축을 푼 패키지에서 `skills/studyvault-tutor` 폴더를 학습할 프로젝트의 `.agents/skills/studyvault-tutor`에 복사합니다. 여러 프로젝트에서 사용하려면 사용자 홈의 `.agents/skills/` 아래에 복사합니다. Codex에서 `$studyvault-tutor 이 프로젝트로 온보딩 볼트를 만들어줘`를 실행합니다. ZIP과 진도 갱신에 쓰는 보조 스크립트는 Python 3.10 이상과 표준 라이브러리로 실행됩니다. [Codex 스킬 설치 경로](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

## 학습 흐름

| 단계 | 결과 |
| --- | --- |
| 볼트 만들기 | 출처 목록, 학습 지도, 상호 연결된 개념·모듈 노트, 접을 수 있는 해설과 연습문제 |
| 퀴즈 풀기 | 진단, 약점 보완, 범위 지정, 심화 복습. 라운드마다 4문항, 문항마다 4지선다 |
| 진도 기록하기 | 개념별 시도·정답·오답 요점과 숙련도. `_studyvault/progress.json`을 바탕으로 `00-Dashboard/Learning-Progress.md` 갱신 |
| 이어서 학습하기 | 동일한 개념 ID와 라운드 기록을 보존한 최신 ZIP 또는 JSON과 노트를 전달 |

자료를 읽을 수 있는 범위가 문서 형식과 계정에 따라 달라집니다. 읽지 못한 페이지, 그림, 파일이나 모듈은 `Source-Map.md`의 검토 범위에 표시합니다. 내장 ZIP 도구에서 한 번에 처리하는 한도는 항목 10,000개와 압축 해제 기준 100 MiB입니다. Claude용 기존 볼트의 노트는 새 볼트의 자료로 재사용할 수 있습니다. 이 포팅의 진도는 첫 퀴즈부터 기록됩니다.

## 출처와 라이선스

원본은 `bevibing/tutor-skills`의 리비전 `397110c`입니다. `tutor-setup`과 `tutor` 동작을 참고했고, 원본 저작권 표기 `Copyright (c) 2026 tak`과 MIT 허가문을 보존했습니다. MIT 조건에 따라 GitHub에서 포크를 만들 의무 없이 수정본을 별도로 배포할 수 있습니다. [원본 리비전](https://github.com/bevibing/tutor-skills/commit/397110c9fefbc6bd5444277686600aec28063c05), [원본 LICENSE](https://github.com/bevibing/tutor-skills/blob/main/LICENSE), [포팅 LICENSE](LICENSE)

이 포팅은 Claude 전용 호출과 설치 과정을 ChatGPT 플러그인 ZIP 및 Codex 스킬 형식으로 옮겼습니다. 첨부 자료 중심의 읽기, 다운로드용 볼트, 라운드 단위의 휴대 가능한 진도 포맷을 추가했습니다. 별도의 서버, API 키, Node.js 또는 `npx`가 필요 없습니다. [Agent Plugin 패키지 형식](https://developers.openai.com/plugins/build/plugins)
