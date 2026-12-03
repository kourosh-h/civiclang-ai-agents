// Demo site B: the same feature, written a little differently over time.
export function feedback(result) {
  if (result === 'right') return { text: 'Correct.', tone: 'green' };
  // the learner pressed "I don't know"
  if (result === 'dont-know') return { text: 'Wrong.', tone: 'red' };
  return { text: 'Wrong.', tone: 'red' };
}
