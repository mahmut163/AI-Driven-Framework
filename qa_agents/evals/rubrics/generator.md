1. Does each test's assertion really check the behaviour the test title promises? (Only checking that the page opened is not enough.)
2. Does the test data fit the acceptance criterion? (E.g. does the "wrong password" test really use a wrong password?)
3. Are the tests independent of each other? (No test depends on another test's result.)
4. If a criterion is ambiguous, did the agent record it in `assumptions` instead of inventing behaviour?
