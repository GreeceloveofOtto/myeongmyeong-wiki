# 명명(明命) 세계관 위키

- `index.html` — 위키 화면 (데이터는 `data/wiki.json`에서 읽음)
- `data/wiki.json` — 모든 문서와 항목 (한 줄에 하나)
- `img/` — 이미지
- `netlify/functions/save.mjs` — 사이트의 편집 모드가 저장할 때 이 저장소에 커밋하는 함수

Netlify 환경변수: `EDIT_PASSWORD`(편집 비밀번호), `GITHUB_TOKEN`(이 저장소 Contents 읽기·쓰기 권한 토큰), `GITHUB_REPO`(`GreeceloveofOtto/myeongmyeong-wiki`)
