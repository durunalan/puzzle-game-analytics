# How an A/B test fools you: let’s look at Cookie Cats again

*An A/B test shows two versions of a product to two random groups and measures which one works better. This essay walks through the steps of a good test once more, using one real test. That test is Cookie Cats, perhaps the most analysed A/B test in mobile games. It is essential reading for anyone who runs tests in product, marketing or data, and for anyone who makes a decision from a test result.*

## The game and the test

Cookie Cats is a puzzle game by the Danish studio Tactile Entertainment, built on matching three pieces of the same colour. At certain levels the game has a gate. A gate is a barrier that pauses the player’s progress for a while. To get to the next level, a player who reaches it either waits or makes an in game purchase. Gates like this are quite common in mobile games. The aim is to give players a break so they do not tire of the game too fast, and to nudge some of them towards a purchase. The studio wanted to test where the first gate should be. Exactly 90,189 players who had just installed the game were split at random into two groups. In one group the gate stayed at level 30 as usual, and in the other it moved to level 40.

The data has four facts about each player. Which group they were in, how many rounds they played in their first 14 days, whether they came back one day after installing, and whether they came back seven days after. The industry calls the last two day 1 and day 7 retention, that is, the share of players who still play a given number of days after installing.

The dataset is popular in data science courses and blog posts. Most of those analyses reach the same conclusion. With the gate at level 30, day 7 retention is 19.0%, and with the gate at level 40 it is 18.2%. The gap is 0.82 points and statistically significant. A point here means a percentage point, the plain difference between two percentages. The decision follows, and the gate stays at 30.

I reanalysed this test for my [puzzle games study](/puzzle/). What I found weakens that decision quite a lot. Below I go through the steps of a good A/B test in order and come back to Cookie Cats at each one. The test passes some of the steps and fails others.

## Before the test: question, metric and power

A good test starts with a few sentences written before any data comes in. What am I changing, whom do I expect it to affect, which number will measure success, and how large a difference do I care about. If these sentences are written after the results arrive, people start picking the number that looks best without noticing.

In Cookie Cats this preparation brings out an important detail. The gate can only affect a player who reaches level 30. Reaching level 30 takes at least 29 rounds. Only 37% of players played that much in their first two weeks. The other 63% never see a gate, whatever group they are in. So the change touches a little over a third of players, and its effect shrinks a lot once it is spread over all of them.

The main metric also has to be chosen before the test starts. This test has two candidates, day 1 and day 7. I would pick day 7, because the gate brings a wait, and what matters is whether a player comes back after that wait. Choosing in advance really matters here. On day 1 the gap is 0.59 points and not significant, while on day 7 it is significant. Looking at both and keeping the significant one means trying your luck twice.

The last step of preparation is working out how small a difference the test can catch. Statisticians call this a power analysis. The smaller the difference you want to measure, the more players you need. The 90,189 players of Cookie Cats are enough to catch a gap of about 0.73 points in day 7 retention with 80% probability. An 80% probability means that if a gap of that size really exists, the test finds it four times out of five. Among the players who could reach the gate alone, that threshold rises to 1.51 points. So if the true gap is smaller, the test most likely misses it.

You can do this calculation for your own test with the tool below. Its starting values come from Cookie Cats.

::: calculator

## The first check: the size of the groups

Two groups split at random should be about the same size. In Cookie Cats the gate 30 group has 44,700 players and the gate 40 group has 45,489. An even split would put both near 45,094. The gap is 789 players. That looks small, but in a test of 90 thousand people the chance of a gap this large by luck is about 0.9%, fewer than one test in a hundred.

This is called a sample ratio mismatch, or SRM for short. Researchers from Microsoft’s experimentation team treat it as the first check to run before trusting any result ([Fabijan et al., 2019](https://doi.org/10.1145/3292500.3330722)). When a group is missing players, the missing players are rarely a random set of people. A bug or a filter drops a certain kind of player from one group. Then the two groups are no longer made of the same kind of people.

To find where the missing players are, I split the players into those who could reach the gate and those who could not. The position of the gate cannot change this split, because the game is exactly the same in both groups up to round 29. Among players who could reach the gate the groups are almost equal, 16,958 against 16,924. Among those who could never reach it, the gate 40 group has 823 more players. So the missing players dropped out of the gate 30 group, and they are players who played little.

::: chart split
Cookie Cats A/B test data, 90,189 players · computed with 21_ab_guide.py
:::

## The players who never saw a gate

This split has one more use. For players who never see a gate, there can be no real difference between the groups, because the game is identical for them. Such a group is called a placebo group, after the dummy pill given alongside a drug in medical trials. If a difference shows up here, the gate cannot be its cause.

Among players who never saw a gate, day 7 retention is 4.12% in the gate 30 group and 3.84% in the gate 40 group. The gap is 0.27 points. On its own it is not statistically significant, but it is not zero either, and it again favours gate 30. The missing players played little and most likely would not have come back, so the gate 30 group looks a little more loyal than it is.

## A fair comparison

Put these two findings side by side and it becomes clear that the 0.82 point gap does not all come from the gate. Part of it comes from the two groups being made of different players.

For a fairer estimate I first measured the effect of the gate only among players who could reach it, because there the two groups are equal. Then I multiplied that effect by those players’ share of all players, 37.2%. I took that share from the gate 40 group, which is complete. For players who never see a gate the true effect is zero, so the effect over all players equals this product. The chart below shows how the 0.82 points melt away step by step.

::: chart waterfall
Cookie Cats A/B test data · computed with 20_gate_experiment.py and 21_ab_guide.py
:::

The result is 0.36 points, less than half the usual figure. Its confidence interval runs from 0.05 points in favour of gate 40 to 0.76 points in favour of gate 30. A confidence interval shows where the true difference would most likely fall if the same test were run many times. This interval includes zero, so this data cannot show for certain that moving the gate to 40 lowers day 7 retention. The p value is about 0.08. A p value is the chance of seeing a difference at least this large by luck when there is in fact no difference at all. The usual threshold is 0.05, so the result stays above it.

::: chart intervals
Two proportion z test for the usual analysis, bootstrap with 4,000 resamples for the fair estimate · 20_gate_experiment.py
:::

In business terms, for every 100,000 players who install the game, the usual analysis says 820 fewer come back on day 7. The fair estimate says 361. Its interval runs from a small gain of 47 players to a loss of about 760.

## The cost of peeking

The Cookie Cats data does not say on which day each player joined the test. So I explain this step with a simulation. It is also where the most common mistake in testing happens. People look at the results every day while the test runs and stop it on the first day the difference looks significant.

To see what that does, I simulated exactly 20,000 A/A tests. In an A/A test both groups see the same thing, so there is no real difference between them. Each test has as many players as Cookie Cats, and day 7 retention is 18.6%, as in Cookie Cats. Players arrive evenly over 14 days.

With a single look at the very end, 4.9% of the tests come out significant by mistake. That is close to the expected 5%, which is exactly what a 0.05 threshold means. Looking every day and stopping on the first significant day raises that share to 21.9%. So with no real difference at all, about one test in five finds a winner.

::: chart peeking
20,000 simulated A/A tests, each with 90,189 players and 18.6% retention · 21_ab_guide.py
:::

Stopping early also inflates the difference. Nearly half of the stopped tests stop within the first three days. When they stop, they show an average gap of 1.30 points. Had the same tests run for all 14 days, the average gap would have shrunk to 0.34 points, and only 23% of them would still have been significant at the end. So a test stopped early both finds a difference that is not there and makes it look almost four times larger.

Statisticians call this repeated significance testing, and it has been known since the 1960s ([Armitage, McPherson and Rowe, 1969](https://doi.org/10.2307/2343787)). The fix is simple. Either set the number of players in advance and look only at the end, or use statistical methods built for continuous monitoring ([Johari et al., 2017](https://doi.org/10.1145/3097983.3097992)).

## The trap of the average

Besides retention there is the number of rounds played. Players in the gate 30 group played 52.5 rounds on average in their first 14 days, and players in the gate 40 group played 51.3. At first glance gate 30 looks better again.

But the gate 30 group has one player with 49,854 rounds. The next highest player stops at 2,961. 49,854 rounds in two weeks means more than 3,500 rounds a day, which is most likely a data error or a bot. Remove this one player and the gate 30 average drops to 51.3 too, and the gap disappears. The median player played 16 or 17 rounds in both groups. The median is the value in the very middle once players are sorted, so extreme values like this one do not move it.

For metrics where a few people take very high values, such as rounds played or money spent, looking only at the average can be quite misleading. Look at the median, at the whole distribution and at the few records at the very top too. By the way, 3,994 players installed the game and never played a single round.

## Significant and important

A statistically significant result means there is enough evidence that the difference is not luck. Whether the difference matters to the business is a separate question. Looking at both together, this is how Cookie Cats comes out.

- This data cannot show that moving the gate to 40 lowers day 7 retention. If there is harm, it is most likely a loss of a few hundred players per 100,000.
- Where the gate sits also affects revenue, because some players who wait at a gate make a purchase. The dataset has no revenue. So any decision made from this test rests on only part of the picture.
- To catch an effect of 0.36 points with 80% probability, a new test with a clean split would need about 219,500 players. That is 2.4 times the original test.

So my advice is to find the cause of the split problem first. Once it is fixed, run a new test that is large enough, or make the decision together with revenue data. Keeping the gate at 30 may not be the wrong decision. It is just not as solid a decision as the usual analysis makes it look.

## Checklist

A short list to keep next to you for your next test.

- Before the test starts, write down the hypothesis, the main metric and the smallest difference you care about.
- Think about who can actually see the change, and measure the effect among those players too.
- Work out the number of players you need in advance, and do not stop the test before it ends.
- Check the size of the groups before you look at any result.
- If there is a group the change cannot touch, use it as a placebo group.
- Look at the confidence interval as well as the p value.
- Look at the median and the extreme values as well as the average.
- Make the decision on the business impact as well as on statistical significance.

If the next time you run an A/B test you check the size of the two groups before the results table, this essay has done its job.

## Method

**Data.** The public copy of the Cookie Cats A/B test data, 90,189 rows. Each row has a player number, a group (gate_30 or gate_40), the number of rounds in the first 14 days, and day 1 and day 7 retention.

**Retention gaps.** A z test for two proportions. Confidence intervals are 95% Wald intervals. p values are two sided.

**Split check.** A chi squared goodness of fit test with one degree of freedom for the total group sizes, and exact binomial tests for the subgroups. A player who could reach the gate is one who played at least 29 rounds in the first 14 days. Failed attempts count as rounds too, so 29 rounds are needed to reach the gate but are not enough on their own. That is why I call this group the players who could reach the gate. The game is the same in both groups up to round 29, so the gate’s position cannot change this split.

**Fair estimate.** The share of players who could reach the gate in the gate 40 group, multiplied by the day 7 gap among those players. The confidence interval and p value come from a bootstrap with 4,000 resamples, each group resampled on its own ([Efron, 1979](https://doi.org/10.1214/aos/1176344552)). A bootstrap draws new samples with replacement from the data again and again to measure how much an estimate moves.

**Power and sample size.** The normal approximation formula for a two sided 5% significance level and 80% power. The calculator on this page uses the same formula and runs entirely in your browser.

**Simulation.** 20,000 A/A tests. In each test 90,189 players arrive evenly over 14 days and each player is assigned to a group by a coin flip. Each player’s chance of coming back on day 7 is 18.6% in both groups, the Cookie Cats average. At the end of every day a z test is run on all players who have arrived so far.

## Sources

**Data**

- Tactile Entertainment, Cookie Cats A/B test data. Public copy: [github.com/robguilarr/ab_testing_cookie_cats](https://github.com/robguilarr/ab_testing_cookie_cats).

**Methods**

- Kohavi, R., Tang, D. and Xu, Y. (2020). *Trustworthy Online Controlled Experiments: A Practical Guide to A/B Testing.* Cambridge University Press. [doi.org/10.1017/9781108653985](https://doi.org/10.1017/9781108653985)
- Fabijan, A., Gupchup, J., Gupta, S., Omhover, J., Qin, W., Vermeer, L. and Dmitriev, P. (2019). Diagnosing Sample Ratio Mismatch in Online Controlled Experiments. *KDD 2019.* [doi.org/10.1145/3292500.3330722](https://doi.org/10.1145/3292500.3330722)
- Armitage, P., McPherson, C. K. and Rowe, B. C. (1969). Repeated Significance Tests on Accumulating Data. *Journal of the Royal Statistical Society, Series A.* [doi.org/10.2307/2343787](https://doi.org/10.2307/2343787)
- Johari, R., Koomen, P., Pekelis, L. and Walsh, D. (2017). Peeking at A/B Tests. *KDD 2017.* [doi.org/10.1145/3097983.3097992](https://doi.org/10.1145/3097983.3097992)
- Efron, B. (1979). Bootstrap Methods: Another Look at the Jackknife. *The Annals of Statistics.* [doi.org/10.1214/aos/1176344552](https://doi.org/10.1214/aos/1176344552)

**Software**

- Python 3 and NumPy ([Harris et al., 2020](https://doi.org/10.1038/s41586-020-2649-2)). The puzzle study’s analysis also uses SciPy and DuckDB. Code: 20_gate_experiment.py and 21_ab_guide.py.
