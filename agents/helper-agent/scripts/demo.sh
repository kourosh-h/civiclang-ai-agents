#!/usr/bin/env bash
# A short demo. Runs without an API key (code and search answers);
# set ANTHROPIC_API_KEY to also see AI answers (about $0.0005 each on Haiku).
set -e
civiclang-helper index
for q in \
  "What does familj mean?" \
  "How long is the YKI speaking test?" \
  "check: Idag jag går till jobbet." \
  "When does the verb come before the subject?" \
  "Which lesson teaches how to start and end a message?" \
  "What is the capital of France?"; do
  echo; echo "> $q"; civiclang-helper ask "$q"
done
echo; civiclang-helper eval
civiclang-helper spend
