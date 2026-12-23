lookahead bias- when you are using a data of future for making trading strategy decision at the present time.
example using data from 2014-2019 to make decision at 2014.



selection bias / data snooping- When you are testing so many strategies then there is a statistical chance that one of them would come out to be right and you use that one good strategy then it is ofcourse fact that it would give good backtest but that is not a right way to do because you have not proved that it is a real edge or not using statistics.(Choosing the best of many strategies after seeing their results, so the winner's performance is inflated by luck.")

&#x20;

multiple testing- when we have a one core idea but just changing parameters of the strategy so that one set can work is usually the multiple testing problem as statistically speaking checking these many strategies will give few good strategies(Multiple testing is the statistical fact: the more tests you run, the more false positives you get. With 20 independent tests at 5%, the chance that at least one passes by luck is 1 − 0.95²⁰ ≈ 64%.)



formation vs trading period- formation period is where the strategy would be made and trading period is where it will be backtested.



walk-forward testing- the trading period doesn't shrink. You repeat a loop: fit on the past, test on the next unseen chunk (say 1 year), move forward one chunk, and repeat. At the end you join all the test chunks into one fully out-of-sample result. The fitting window can either expand (keep all the history) or roll (keep, say, the last 5 years).



regime change- Regimes are the underlying conditions which are constant for a period



cointegration- this is the important one, because cointegration is not correlation, and it's the foundation of the whole project.

Correlation is about whether returns move together day to day.

Cointegration is about prices: each price wanders without a fixed level, but some combination of them (the spread A − βB) keeps pulling back to a mean.

A picture to remember: a drunk man walking his dog. Each of them wanders randomly, but the leash keeps them close. The leash is cointegration.



hedge ratio- Hedge ratio is the relative amounts to buy and sell of the underlying assets so to hedge the risk of losing money.("How many units of stock B to trade per unit of A, so that the spread A − βB is market-neutral and mean-reverting.")



z-score- z score is how much wobbles away the measured quantity is from true mean.



deflated Sharpe ratio-

