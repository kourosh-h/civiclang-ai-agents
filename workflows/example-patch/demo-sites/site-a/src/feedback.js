// Demo site A: the message shown after a quiz answer.
export function feedback(result) {
  if (result === 'right') return { text: 'Correct.', tone: 'green' };
  if (result === 'dont-know') return { text: 'Wrong.', tone: 'red' };
  return { text: 'Wrong.', tone: 'red' };
}
