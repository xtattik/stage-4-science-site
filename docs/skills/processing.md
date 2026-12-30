# Processing: make sense of your results

<!-- syllabus-box: made by tools/syllabus_boxes.py -->
<div data-search-exclude markdown>

??? note "Syllabus mapping (Stage 4, for teachers)"

    **Working scientifically** (SC4-WS-05)

    - [Organise data using graphs, keys, models, diagrams, tables and spreadsheets](#graphing)
    - [Include sources, titles, labels and scales when displaying data in a graph](#graph-checklist)
    - [Select the best graph type for a single dataset and justify the choice](#choosing-the-right-graph)
    - [Calculate the mean and range of a dataset](#averages-and-other-calculations)

    **Working scientifically** (SC4-WS-06)

    - [Assess the reliability of data by comparing it with other sources, including published science](#compare-your-results-with-other-sources)
    - [Identify patterns and relationships in graphs, keys, models, diagrams, tables and spreadsheets](#describing-a-trend)
    - [Identify data that supports or refutes a testable statement or proposed solution](#part-1-how-do-our-results-relate-to-our-aim-or-hypothesis)
    - [Use scientific understanding to draw conclusions from student data and secondary sources](#conclusion)
    - [Evaluate the method and data quality and identify improvements](#part-2-can-we-trust-our-results)

    **Observing the Universe** (SC4-OTU-01)

    - [Tabulate and graph data to identify trends, patterns and relationships and draw conclusions](#graphing)

    **Data science 1** (SC4-DA1-01)

    - [Run repeated trials, compare mean and range across groups, and discuss accuracy and reliability](#reliability)
    - [Analyse student datasets for patterns and test consistency with a prediction](#describing-a-trend)

    These are short summaries, not the official wording. Check the [NESA syllabus](https://curriculum.nsw.edu.au/learning-areas/science/science-7-10-2023/content){ target="_blank" rel="noopener" } when you write a program.

</div>
<!-- /syllabus-box -->

**Processing means working out what useful information your experiment gives you: tidy the data, calculate, graph, look for patterns, check whether you can trust the results, and then write your discussion and conclusion.**

!!! info "Before you start"
    - You have recorded results, ideally from several **trials** (see [Performing](performing.md)).
    - You know what your independent and dependent variables are (see [Planning](planning.md)).

<!-- workbook-link: managed by workbooks/build.py -->
!!! abstract "Workbooks: Processing data and information and Analysing data and information"
    Make your own notes as you read. Each printable workbook has note scaffolds, practice questions at every level of the [rubric](../resources/rubrics.md), a self-check and answers.

    - [Processing data and information (PDF)](../files/workbooks/processing-data.pdf)
    - [Analysing data and information (PDF)](../files/workbooks/results-analysis.pdf)
<!-- /workbook-link -->

This is where we work out what useful information (if any) we can get from our experiment. There are three common report sections for this stage: **calculations**, **discussion** and **conclusion**. Calculations can be thought of as part of the discussion, but sometimes people give them their own section, especially if they are long or complicated.

## Cleaning your data

Depending on how you collected your results, you may need to **clean** your data before you process it. Cleaning means tidying up the format and dealing with missing results and errors.

- **Be a data detective!** Hunt for typos, weird stuff or missing information in your numbers.
- **Missing information?** Decide whether you can ditch those rows, fill in a good guess (based on the other data) or leave them blank. It depends on your project. In science we will mostly leave it blank, but there are some exceptions.
- **Doubles:** find any numbers that snuck in twice and get rid of them. Make sure they really are doubles, not just two very similar results.
- **Make it consistent!** Fix how things are written (uppercase and lowercase), shorten long words (for example centimetres to cm), and make sure everyone uses the same units (cm or m? min or s?).
- **Outliers:** data detectives on high alert! An **outlier** is a number way outside the norm. Find them and decide whether they are real or mistakes. You might need to ditch them, or check them extra carefully.

!!! misconception "Common mix-up"
    **Wrong idea:** An outlier is a mistake, so I can just ignore it.

    **Actually:** Just because it is an outlier doesn't mean you can ignore it. Sometimes outliers are real results. Other times we know what went wrong and why. Or we choose to leave one out because it won't apply to most of the population the way the other results will, so we treat it as a special case.

All of these cleaning rules are **relative**. How you clean your data, and deal with its structure, missing values and odd results, depends on the project. There is no magic rule that fits every situation.

## Averages and other calculations

### Calculating a mean by hand

If you did several trials, you should calculate an **average** (also called the **mean**) and use it as the main point for analysing your results.

\[ \text{mean} = \dfrac{\text{sum of values}}{\text{number of values}} \]

**Worked example**

Your results are 3.4, 6.2, 4.1, 4.7, 5.0 and 3.8.

- Count the results: there are **6** results.
- Add them together: \(3.4 + 6.2 + 4.1 + 4.7 + 5.0 + 3.8 = 27.2\)
- Divide by the number of results: **\(27.2 \div 6 = 4.53\)**

Your average should look reasonable. It should sit within all your other results. If it looks way off what you would expect, double-check your working.

For example, if you accidentally did \(6 \div 27.2\) instead of the correct order, you would get 0.22. That is nothing like any of the results, so you would go back and check for a mistake, such as dividing the wrong way round or mistyping a decimal point.

If you decide to ignore any outliers, remember to adjust the number of results in your average calculation. Otherwise your average will still be off.

### Calculating a mean in Excel

1. Place all your results in a single column in Excel.
2. Leave a blank cell below the data.
3. Select all the data **and** the blank cell.

    <figure markdown="span">
      ![A spreadsheet with six results in cells C5 to C10 selected, together with the empty cell C11 below](../images/skills/processing/spreadsheet-average-step-1.svg){ width="560" }
      <figcaption>Select your results and the empty cell below them.</figcaption>
    </figure>

4. Go to the 'Formulas' tab.
5. Select the drop-down arrow below the ∑ symbol and click 'Average'.
6. Done! You can format the decimal places as needed.

    <figure markdown="span">
      ![The Formulas tab open, with the AutoSum drop-down showing Sum, Average, Count Numbers, Max and Min, and Average highlighted](../images/skills/processing/spreadsheet-average-step-2.svg){ width="560" }
      <figcaption>On the Formulas tab, open the AutoSum (Σ) drop-down and click Average.</figcaption>
    </figure>
    <figure markdown="span">
      ![Cell C11 now shows 4.533333 and the formula bar shows =AVERAGE(C5:C10)](../images/skills/processing/spreadsheet-average-step-3.svg){ width="560" }
      <figcaption>The mean appears in the empty cell. Round it sensibly (4.53).</figcaption>
    </figure>

Or you can type `=AVERAGE(cell range)` into the blank cell, where the cell range is the addresses of your Excel cells. For example, if the data is in cells C5 to C10, you would type `=AVERAGE(C5:C10)`.

<figure markdown="span">
  ![The formula =AVERAGE(C5:C10) typed into cell C11, with a dashed border around the cells C5 to C10](../images/skills/processing/spreadsheet-average-step-4.svg){ width="560" }
  <figcaption>Or type the formula yourself.</figcaption>
</figure>

### Other calculations

If you look at the menu below the ∑, you will see you can also easily do a count, find the maximum and minimum and more.

See [Simple statistics](#simple-statistics) below for some other ideas for calculations, including some optional extras.

## Simple statistics

When you are analysing your data, there are things you can do to help make sense of what the numbers are telling you. (This assumes you have measurements, or numbers of some kind.)

You don't have to calculate every one of these for every investigation. Think about whether it will give you information that is relevant to your hypothesis **and/or** the quality of your experiment.

Some things to think about working out for your data:

- **Maximum value:** the highest value in your results.
- **Minimum value:** the lowest value in your results.
- **Average (mean):** approximately the middle of your results, based on **value**. It can be pushed unexpectedly higher or lower by outliers or extreme results, so look over your data and don't just accept the numbers without checking.
- **Median:** the result that is right in the middle of your data by **count** (the same number of results above and below). It is very useful to compare to the average, because it helps you see whether your data is likely to have outliers or extremes.
- **Mode:** the most common result, the value that is repeated the most often.
- **Range:** the size of the gap between your maximum and minimum values.

??? extension "Extension: standard deviation, error and more"

    *This part is optional. It goes beyond what you need in Year 7 or 8, but it is here if you want a challenge or you are planning a bigger project, such as one of your depth studies.*

    You can use formulas in Excel to find the **standard deviation**, confidence intervals and a bunch of other, far more in-depth statistical analysis. We won't need these much in Stage 4 and 5 (Years 7-10).

    - **Standard deviation:** a slightly more advanced statistic that tells you how big the spread of your data is from the average value. Excel can calculate this for you without all the complicated maths.
    - **Error:** this is the **uncertainty** in your results.

    Every measuring device has a limit to how precise or accurate it is (see [Can we trust our results?](#can-we-trust-our-results) below). For example, imagine using a ruler that only has cm markings, not mm markings. It is hard to measure 6.5 cm on that ruler. Some people might guess 6 cm and some might guess 7 cm. They are close, but not truly accurate.

    Every time we measure something, we add those errors together. So if an experiment has 5 measurements, there are 5 errors to consider, and the final result might be slightly higher or lower than what we recorded.

    This is often written as ± followed by a unit or a percentage. For example, 6 cm (± 0.5 cm) or 345.6 (± 2.2%). There are also statistical errors that can be calculated.

    All of this can be hard to calculate, and no one expects it in Year 7 or 8. But if you want a challenge, you can learn about errors and try to include them in your results!

## Graphing

A good graph turns a table full of numbers into a picture. It lets you **see** patterns and trends in seconds that might take ages to spot in a table.

!!! tip "Try it: Graphing Lab"
    The **[Graphing Lab](https://classroom-sims.xtattik.workers.dev/graphing-lab/?mode=why){target="_blank" rel="noopener"}** shows why scientists graph their results. Then explore the **[four graph types](https://classroom-sims.xtattik.workers.dev/graphing-lab/?mode=types){target="_blank" rel="noopener"}** and practise choosing the right one in Levels 1 to 3.

<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/u88QFAzdyxk?rel=0" title="How to Create a Line Graph (MooMooMath and Science)" loading="lazy" allowfullscreen></iframe></div>

<p class="video-caption">🎥 <strong>How to Create a Line Graph</strong> (MooMooMath and Science; 5:10)</p>

### Choosing the right graph

| Graph type | Use it when your independent variable is... | Example |
| --- | --- | --- |
| **Column / bar graph** | **Categories** (names or types, not numbers) | Average tomato size for each *type* of fertiliser |
| **Line graph** | **Numbers** that change continuously, especially **time** | Height of a tomato plant measured every week |
| **Scatter graph** (with a line of best fit) | **Numbers**, where you want to see if two things are related | Amount of fertiliser (g) vs number of tomatoes per plant |
| **Pie chart** | Showing **parts of a whole** (percentages) | What percentage of the nutrients in a fertiliser are nitrogen, phosphorus and potassium. *(Rarely used for experiment results!)* |

### Which variable goes on which axis?

Remember **DRY MIX**:

- **D**ependent variable (the one that **R**esponds) goes on the **Y**-axis (up the side).
- **M**anipulated (**I**ndependent) variable goes on the **X**-axis (along the bottom).

So for our tomato experiment, the fertiliser goes along the bottom, and the tomato size goes up the side.

### Graph checklist

A good science graph has:

- A **title** that says what the graph shows (for example, "The effect of fertiliser type on average tomato mass").
- The **independent** variable on the x-axis and the **dependent** variable on the y-axis.
- **Axis labels with units** (for example, "Average mass (g)").
- An **even scale** on each axis. The gaps between numbers must be equal (for example 0, 5, 10, 15... not 0, 5, 12, 20).
- A scale that uses **most of the space**, not a tiny graph squashed into one corner.
- Accurately plotted points (small crosses or dots), drawn in pencil if by hand.
- A **key** (legend) if there is more than one set of data on the graph.
- For scatter and line graphs, a smooth **line of best fit** where appropriate.

<figure markdown="span">
  ![A labelled column graph of average tomato mass for four fertiliser types, and a scatter graph with a line of best fit, with numbered ticks for each checklist item](../images/skills/processing/graph-checklist.svg)
  <figcaption>Two graphs that tick every box on the checklist.</figcaption>
</figure>

!!! tip "Try it: build a graph"
    In the Graphing Lab's **[build a graph](https://classroom-sims.xtattik.workers.dev/graphing-lab/?mode=build&task=1){target="_blank" rel="noopener"}** challenges, you choose the axes, labels, scales and title, plot the points, and then check your graph against this checklist.

### Lines of best fit

A **line of best fit** is a single smooth line (straight or gently curved) that follows the general trend of the points. It should have roughly the same number of points above and below it.

*Think of it like this:* 🚗 A line of best fit is like the road through a town. Not every house is right on the road, but the road shows the general direction everything is heading.

!!! misconception "Common mix-up"
    **Wrong idea:** I should join the dots with a zigzag "dot-to-dot" line.

    **Actually:** Real data always has a little bit of random error. A smooth line of best fit shows the overall pattern, and a dot-to-dot zigzag hides it.

<figure markdown="span">
  ![The same data drawn as a zigzag dot-to-dot line, and with one straight line of best fit through the middle](../images/skills/processing/best-fit-vs-dot-to-dot.svg)
  <figcaption>Same data, two ways. Only one shows the trend.</figcaption>
</figure>

### Describing a trend

When you write about your graph in the discussion, describe the pattern using both variables:

- "*As the [independent variable] increased, the [dependent variable] increased.*"
- "*As the [independent variable] increased, the [dependent variable] decreased.*"
- "*There was no clear relationship between the [independent variable] and the [dependent variable].*"

Then back it up with numbers from your data (for example, "*...from an average of 45 g with no fertiliser to 72 g with RichGro*").

### Graphing in Excel

1. Put your data in two columns, with the independent variable on the left and the dependent variable (usually your averages) on the right.
2. Select both columns of data, including the headings.
3. Go to the 'Insert' tab and choose 'Recommended Charts' (or pick the chart type yourself).
4. Click the chart, then the green '+' button (Chart Elements) to add a **Chart Title** and **Axis Titles**.
5. For a scatter graph, tick 'Trendline' in Chart Elements to add a line of best fit.
6. Check your graph against the checklist above. Excel doesn't always get it right!

## Discussion

The **discussion** is where we process the results. We calculate averages, maximum and minimum values, draw graphs, do statistics and, hopefully, identify patterns or trends that help us test our hypothesis. Then we write about what we have discovered (or possibly what went wrong and stopped us!).

There are 2 main parts to the discussion.

### Part 1: How do our results relate to our aim or hypothesis?

*Is there a pattern? Is there obviously no pattern where we thought there might be one? What's the **evidence** from our data in either case?*

As we write, we should link what we observed (or failed to observe) to our aim and hypothesis. Graphs can be really helpful for seeing patterns and relationships.

*If we were looking for big, juicy tomatoes as we changed fertilisers, did we see any? How many? How big? Does that match our predictions?*

If we find a pattern, we should try to explain **why** it happens (which may be related to our hypothesis). This can lead to future experiments to double-check our thoughts. Similarly, if we find no pattern, or something different to our hypothesis, we should try to explain why. That can also lead to future experiments.

Remember, the best thing to see or hear in science is mostly not "*that worked as planned*" but "*oh, I didn't expect that! Why did it do that?*"

### Part 2: Can we trust our results?

We also check how **accurate**, **reliable** and **valid** our experiment was (see [Can we trust our results?](#can-we-trust-our-results) below). These checks make sure we can trust the observations we made about the patterns we saw. In short: did we choose suitable equipment? Did we use it properly? Did we get consistent results?

The discussion can be a paragraph or several pages, depending on what is needed. There is no magic minimum or maximum length.

## Can we trust our results?

Scientists check three things about an experiment: **accuracy**, **reliability** and **validity**.

### Accuracy

**Accuracy** is how close a measurement is to the true value. It can also be described as a measure of how much we have reduced *systematic errors* (errors in your equipment or processes). A **systematic error** is a fault that pushes your results the same way every time.

Imagine you're playing darts! You aim for the bullseye, but your throws land a little left or right. That's like **accuracy** in science experiments. It's how close your results are to the "bullseye": the true or accepted value.

But here's the tricky part: there's no perfect bullseye in science. Even the best darts players (scientists!) miss sometimes. So how do we know if our experiment is "accurate enough"?

**Here's how scientists assess accuracy:**

- **Compare to known values.** If you're measuring something with a known answer (like the boiling point of water), see how close your results are.
- **Check your equipment.** If a recipe calls for 250 mL (1 cup) of milk, but you just use a random glass that's "probably about 1 cup", you might not get the cake you wanted. It's the same in science. Choose equipment that can measure what you want and has been **calibrated** properly (tested to make sure it reads the correct value).
- **Consider the purpose.** Is it OK if your cake is a bit lopsided? For science, it depends! If you're testing a new recipe, even a small difference matters. But if you're just making a snack, who cares? If you're measuring the heights of people, the nearest cm is good enough. We don't need the nearest mm (or smaller). But if you're measuring how fast hair grows per day, measuring fractions of a mm might be necessary to get good results.

Remember, scientists are always striving for bullseyes, but sometimes "close enough" to the bullseye is still scientifically valuable!

### Reliability

**Reliability** is about consistency: how close repeated measurements or experiments are to each other. It can also be described as a measure of *random errors*. A **random error** is a small, unpredictable difference between one measurement and the next.

There are 2 main types of reliability:

- **Internal reliability**, also called **precision**: how close the results are for one repeated measurement within a larger experiment.
- **External reliability**: how consistent the results are when a whole experiment, or a large, complex measurement, is repeated.

*A note: NESA (the NSW syllabus authority) has no formal definition for precision and treats it as a part of reliability. If you come across a website or resource that talks about precision, that is what it means.*

Imagine you're playing a bowling game with your friends. You throw the ball, hoping to knock down all the pins. But what if sometimes you hit a strike, other times you get a gutter ball, and then sometimes something in between? That's the opposite of **reliability**!

Reliability means getting the same results (or similar ones) **every time you repeat the experiment**. It's like bowling and consistently hitting at least some pins on each throw, even if they're not always strikes.

**Why is reliability important?**

Think of it like building a Lego castle. If you use unreliable bricks that sometimes fall apart, your castle will keep collapsing! In science, unreliable results mean shaky conclusions. We need consistent results to be sure that what we're observing is real and not just a fluke.

**How do scientists check for reliability?**

- **Do it again!** Scientists repeat experiments multiple times. If they get similar results each time, it's a good sign of reliability. The more consistent the results, the more reliable the experiment.
- **Change up the players.** Sometimes scientists get other people to do the experiment, like swapping turns in bowling. If those people get similar results too, it shows the experiment is reliable and not just one person's doing.
- **Look for patterns.** Even if results aren't identical, are there consistent patterns or trends? If so, the experiment might still be reliable, even if it isn't perfectly repeatable.

**Remember:** perfect reliability is rare, like always getting strikes in bowling. But like bowling a decent score consistently, small variations don't mean the game isn't fun or informative!

### Compare your results with other sources

Another good way to judge your results is to compare them with **other sources**. If other people's results agree with yours, it is more likely that your results are reliable.

- **Other groups in your class** who did the same experiment. Are their results close to yours? If one group is very different, check what they did differently.
- **Published values** in a reliable source, such as a science textbook, a government or university website, or a museum. For example, the density of water is about 1 g/mL, and the boiling point of pure water is 100 °C at sea level.
- **Published science.** Look for an experiment on the same topic that a scientist has done, and see whether your trend matches theirs.

If your result is different, don't just ignore it, and don't change your numbers. Instead, write in your discussion **how** it is different and think about **why**. Maybe your equipment was not accurate, or a variable changed, or the published value was found under different conditions.

You can work out how far off you are with a **percentage difference**:

\[ \text{percentage difference} = \frac{|\text{your result} - \text{published value}|}{\text{published value}} \times 100 \]

**Worked example:** A group finds that aluminium has a density of 2.9 g/cm³. The published value is 2.7 g/cm³.

\( \text{difference} = 2.9 - 2.7 = 0.2 \) g/cm³

\( \text{percentage difference} = 0.2 \div 2.7 \times 100 = 7.4\% \)

A difference of about 7% is quite small. It suggests the method was reasonably accurate, but you should still say what might have caused the small difference.

### Validity

Imagine you're playing detective, trying to solve a mystery. You gather clues: fingerprints, witness statements, maybe even a suspicious-looking feather. But what if those clues don't actually lead you to the culprit? That's like **validity** in science experiments.

**Validity** means your experiment actually **measures what you intend to measure**, and your results **accurately reflect what's happening**. In detective terms, it's like making sure your clues truly point to the right suspect!

**Why is validity important?**

Think of it like baking a cake. You follow the recipe perfectly, but you accidentally use salt instead of sugar. Even if the cake is delicious, it's not a valid "sweet cake" experiment! In science, if your experiment isn't valid, your conclusions won't be true reflections of what you're studying. It's like drawing the wrong conclusions about the mystery from misleading clues.

**How do scientists check for validity?**

- **Double-check the design.** Did you set up the experiment in a way that truly tests what you want to know? Are there any uncontrolled variables that might mess with your results? It's like making sure your clues are actually relevant to the crime scene.
- **Consider other explanations.** Could your results be caused by something else besides the factor you're testing? Maybe the cake tasted salty because the salt shaker was next to the sugar. Scientists think critically about other explanations to make sure their results are valid.
- **Compare to existing knowledge.** Does your experiment fit with what's already known about the topic? If your cake defies all baking laws, it might be time to re-examine your ingredients or methods. Valid experiments should fit within the broader scientific understanding.

**Remember:** just like perfect bowling scores or flawless Lego castles, perfect validity is rare. But even with some wiggle room, a valid experiment is like having solid leads in your mystery. It puts you on the right track to uncovering the truth! So next time you design an experiment, think carefully about the clues you're collecting, and make sure they lead you to a valid and exciting scientific discovery!

### Accuracy, reliability and validity side by side

This table is taken from the NESA website. It is a nice summary of how the terms can be defined and used.

| **Term** | **Working definition**<br>**(a simple, plain-language description of the terms)** | **NESA definition**<br>**(from the Syllabus)** | **Joint Committee for Guides in Metrology (JCGM) definition** | **Synonym** | **Notes** |
| --- | --- | --- | --- | --- | --- |
| **Accuracy** | The extent to which a measured value agrees with its true value (that is, the reference value). | Accuracy estimated taking into consideration the evident sources of error and the limitations of the instruments used in making the measurements. | The closeness of agreement between a measured quantity value and a true quantity value of the measurand (the quantity that is measured). | Exact | Requires prior knowledge about the measurand (for example reference values). |
| **Precision** | The extent to which multiple measurements, made under identical or similar conditions, agree with each other. | Not defined | The closeness of agreement between measured quantity values obtained by replicate measurements on the same or similar objects under specified conditions. | Internal reliability<br>Dispersion<br>Spread | **Measurement precision:** applied to repeated measurements in a single experiment.<br>**Instrument precision:** the precision of measuring devices (analogue and digital). |
| **Reliability** | The extent to which the findings of repeated experiments, conducted under identical or similar conditions, agree with each other. | An extent to which repeated observations and/or measurements taken under identical circumstances will yield similar results. | Not defined | Consistency<br>Repeatability<br>Reproducibility<br>Stability | **External reliability:** the reliability of measurements across multiple experiments. |
| **Validity** | The extent to which an experiment addresses the question under investigation. | The extent to which the processes and resultant data measure what was intended (Stage 4 or 5). | Where the specified requirements [of an experiment or instrument] are adequate for its intended use. | Internal validity | **External validity:** the extent to which the results of a study can be generalised (for example extrapolated). |

!!! misconception "Common mix-up"
    **Wrong idea:** Accurate and reliable mean the same thing.

    **Actually:** **Accurate** means close to the **true value**. **Reliable** means close to **each other** when you repeat the experiment. You can get very consistent results that are all wrong, for example if a scale always reads 2 g too high.

<figure markdown="span">
  ![Four dartboards: darts on the bullseye and close together; close together but off-centre; spread around the bullseye; and scattered everywhere](../images/skills/processing/accuracy-reliability-darts.svg)
  <figcaption>Accuracy is hitting the bullseye; reliability is landing close together.</figcaption>
</figure>

## Conclusion

The **conclusion** is the final statement that sums up your investigation. You should refer back to your aim and/or hypothesis. It should be no more than 2 sentences, and an absolute maximum of 3 (at least until Years 11 and 12). If you are writing more than that, you are probably adding things that should have been in the discussion.

Using our tomato plant and fertiliser example, an appropriate conclusion could read something like this:

*"In conclusion, our research and hypothesis predicted that the high phosphorus content of the RichGro fertiliser would improve the quality of the tomato plants. Our results showed that all of the fertilisers produced bigger tomatoes than the control (no fertiliser), but there was very little difference between RichGro and the cheaper generic fertilisers, so we conclude that cheaper, generic fertilisers are just as effective at producing quality tomato plants."*

## Key words

| Term | Meaning |
| --- | --- |
| Processing | Working out what your results mean. |
| Cleaning data | Tidying up your data by fixing typos, missing values and inconsistent units. |
| Outlier | A result that is way outside the norm. |
| Mean (average) | The sum of all the values divided by the number of values. |
| Maximum | The highest value in your results. |
| Minimum | The lowest value in your results. |
| Median | The middle result when the data is put in order. |
| Mode | The result that appears the most often. |
| Range | The gap between the maximum and the minimum. |
| Standard deviation | (Extension) A statistic that shows how spread out your data is from the average. |
| Error (uncertainty) | (Extension) How far off a measurement might be, often written with a ± sign. |
| Line of best fit | A smooth line that follows the general trend of the points on a graph. |
| Discussion | The part of a report where you explain your results and whether you can trust them. |
| Accuracy | How close a measurement is to the true value. |
| Systematic error | A fault in your equipment or process that pushes your results the same way every time. |
| Calibrated | Tested to make sure an instrument reads the correct value. |
| Reliability | How close repeated measurements or experiments are to each other. |
| Random error | A small, unpredictable difference between one measurement and the next. |
| Precision | How close repeated measurements within one experiment are to each other (internal reliability). |
| Validity | Whether your experiment measures what you meant it to measure. |
| Conclusion | A short final statement that sums up your investigation and refers back to your aim or hypothesis. |
| Percentage difference | How far your result is from a published value, as a percentage of the published value. |
