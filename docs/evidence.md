# 항목 1 · Mini Git 실행 증빙

[README로 돌아가기](../README.md) · [실습 명령어 전체](demo.txt) · [테스트 코드](../test_mini_git.py)

[01 초기화](#01-init) · [02 브랜치](#02-branch) · [03 로그](#03-log) · [04 경로](#04-path) · [05 조상](#05-ancestors) · [06 검색과 정렬](#06-search)

VS Code 확장 개발 호스트의 통합 터미널에서 실습용 스크립트로 [main.py](../main.py)에 [예제 명령](demo.txt)을 순서대로 전달했습니다. 같은 세션을 유지하면서 단계마다 화면을 비웠습니다. **파란색은 입력한 명령, 검은색은 프롬프트와 실행 결과입니다.**

### 실습에서 만든 커밋

왼쪽이 부모입니다. 000005는 첫 커밋 전에 만든 빈 브랜치에서 시작했으므로 나머지 네 커밋과 연결되지 않습니다.

~~~text
000001 Start project ─┬─ 000002 Add login ── 000003 Fix login   (feature)
                      └─ 000004 Add payment                     (main)

000005 Independent root                                         (empty)
~~~

## 01 INIT

[원본 01](screenshots/01-INIT.jpg) · [초기화 코드](../repository.py#L54) · [HEAD 확인 테스트](../test_mini_git.py#L17)

`INIT "Alice Kim"`을 실행하면 `Current branch: main`과 `Current user: Alice Kim`이 표시됩니다. 테스트에서는 HEAD가 main이고 첫 커밋 자리가 비어 있는지도 확인합니다.

![INIT 실행 직후 main 브랜치와 Alice Kim이 표시된 VS Code 터미널](screenshots/01-INIT.jpg)

## 02 BRANCH

[원본 02](screenshots/02-BRANCH.jpg) · [브랜치 생성과 전환 코드](../repository.py#L63)

`BRANCH feature`로 분기하고 `SWITCH feature`로 전환했습니다. 커밋 결과의 대괄호를 보면 `[feature 000002]`, `[feature 000003]`이 이어집니다. `SWITCH main` 뒤에는 `[main 000004]`가 표시됩니다.

![feature에서 두 번 커밋한 뒤 main으로 돌아와 결제 커밋을 생성한 화면](screenshots/02-BRANCH.jpg)

## 03 LOG

[원본 03](screenshots/03-LOG.jpg) · [위상 정렬 코드](../algorithms.py#L53)

**왜 000004가 000003보다 먼저 나올까요?** 000001의 자식인 000002와 000004가 먼저 대기열에 들어갑니다. 000002를 출력하면 그 자식 000003이 대기열 뒤에 들어갑니다. 따라서 두 브랜치 모두 부모가 자식보다 먼저 나옵니다.

![LOG 결과가 000001, 000002, 000004, 000003 순서인 화면](screenshots/03-LOG.jpg)

## 04 PATH

[원본 04](screenshots/04-PATH.jpg) · [최단 경로 코드](../algorithms.py#L39)

|입력|결과|확인할 점|
|---|---|---|
|`PATH 000003 000004`|`000003->000002->000001->000004`|공통 부모를 거쳐 다른 브랜치로 이동합니다.|
|`PATH 000001 000005`|`No path`|두 커밋은 모두 존재하지만 연결된 길이 없습니다.|

![브랜치 사이의 최단 경로와 독립된 커밋에 대한 No path 결과](screenshots/04-PATH.jpg)

## 05 ANCESTORS

[원본 05](screenshots/05-ANCESTORS.jpg) · [조상 탐색 코드](../repository.py#L112)

`ANCESTORS 000003`은 부모 000002와 그 부모 000001을 차례로 출력합니다. 자기 자신과 다른 브랜치의 000004는 제외됩니다. `ANCESTORS 000001`은 더 거슬러 올라갈 부모가 없어 `No commits`를 출력합니다.

![두 단계의 조상 목록과 루트 커밋의 빈 목록을 확인한 화면](screenshots/05-ANCESTORS.jpg)

## 06 SEARCH

[원본 06 검색](screenshots/06a-SEARCH.jpg) · [원본 06 정렬](screenshots/06b-SORT.jpg) · [역색인 코드](../repository.py#L19) · [병합 정렬 코드](../algorithms.py#L5)

|입력|확인한 결과|
|---|---|
|`SEARCH login`|`Add login`, `Fix login` 두 건만 표시됩니다.|
|`SEARCH --author="Alice Kim"`|작성자가 일치하는 다섯 건이 표시됩니다.|
|`SEARCH --author=Bob`|일치하는 작성자가 없어 `No commits`가 표시됩니다.|
|`LOG --sort-by=date`|000001부터 000005까지 시간순으로 표시됩니다.|
|`LOG --sort-by=author`|이름이 모두 같아 생성 순서가 유지됩니다.|

작성자 이름이 다른 경우는 [test_sort](../test_mini_git.py#L44)에서 검증합니다. 먼저 만든 커밋의 작성자는 Alice Kim이고 다음 작성자는 A입니다. 작성자순으로 정렬하면 나중에 만든 A의 커밋이 먼저 나오는지 확인합니다.

### 키워드와 작성자 검색

![login 2건, Alice Kim 5건, Bob 0건](screenshots/06a-SEARCH.jpg)

### 날짜순과 작성자순 정렬

![날짜순과 작성자순으로 출력한 커밋 다섯 건](screenshots/06b-SORT.jpg)

[맨 위로](#항목-1--mini-git-실행-증빙) · [README로 돌아가기](../README.md)
