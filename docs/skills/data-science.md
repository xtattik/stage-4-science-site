# Data science and models

<!-- syllabus-box: made by tools/syllabus_boxes.py -->
<div data-search-exclude markdown>

??? note "Syllabus mapping (Stage 4, for teachers)"

    **Working scientifically** (SC4-WS-04)

    - [Use a range of reliable secondary sources and acknowledge them](#where-does-scientific-data-come-from)

    **Working scientifically** (SC4-WS-05)

    - [Extract information from texts, diagrams, flow charts, tables, databases, graphs and multimedia](#finding-information-in-different-sources)
    - [Calculate the mean and range of a dataset](#how-good-is-my-data-mean-range-and-outliers)

    **Working scientifically** (SC4-WS-07)

    - [Identify cause-and-effect relationships and develop models to explain phenomena](#what-is-a-scientific-model)

    **Data science 1** (SC4-DA1-01)

    - [Examine a range of data sources and their applications](#where-does-scientific-data-come-from)
    - [Examine the digital footprint of online activities and safe engagement with digital systems](#safe-use-of-data-online-your-digital-footprint)
    - [Recognise data science as an interdisciplinary field using statistics, scientific methods and algorithms](#what-is-data-science)
    - [Identify that a scientific model is a representation based on data and observations](#what-is-a-scientific-model)
    - [Identify examples of types of models used by scientists](#types-of-models)
    - [Analyse a model to identify data and trends and generate predictions](#analysing-a-model)
    - [Identify that computer-based models simulate phenomena and let variables be changed](#computer-models)
    - [Identify the data and observations scientists use to develop a model](#from-model-to-theory)
    - [Outline how scientists develop workable theories from models](#from-model-to-theory)
    - [Formulate scientific questions that can be addressed with data](#asking-questions-that-data-can-answer)
    - [Run repeated trials, compare mean and range across groups, and discuss accuracy and reliability](#how-good-is-my-data-mean-range-and-outliers)
    - [Create a model that explains an observable phenomenon](#types-of-models) *(practical)*

    Points marked *practical* need a class activity too. This page has the background.

    These are short summaries, not the official wording. Check the [NESA syllabus](https://curriculum.nsw.edu.au/learning-areas/science/science-7-10-2023/content){ target="_blank" rel="noopener" } when you write a program.

</div>
<!-- /syllabus-box -->

**Data science is using data to answer questions and make predictions. A model is a simplified way of showing how something works, built from data and observations.** This page covers where scientists get data, how to read it, how to stay safe with your own data online, and how models help us explain the world.

!!! info "Before you start"
    - You have made and recorded observations (see [Perceiving](perceiving.md) and [Performing](performing.md)).
    - You have graphed and described a trend (see [Processing](processing.md)).

<!-- workbook-link: managed by workbooks/build.py -->
!!! abstract "Workbooks: Data and scientific inquiry and Scientific models"
    Make your own notes as you read. Each printable workbook has note scaffolds, practice questions at every level of the [rubric](../resources/rubrics.md), a self-check and answers.

    - [Data and scientific inquiry (PDF)](../files/workbooks/data-and-inquiry.pdf)
    - [Scientific models (PDF)](../files/workbooks/scientific-models.pdf)
<!-- /workbook-link -->

## What is data science?

**Data** is information collected from observations and measurements. **Data science** is the field that finds patterns in large amounts of data and uses them to answer questions.

It is **interdisciplinary**. It combines three things:

- **Statistics:** the maths used to find patterns in numbers, such as averages and trends.
- **Scientific methods:** asking testable questions and using evidence.
- **Computing:** using **algorithms** (step-by-step instructions that a computer follows) to sort and analyse more data than a person could handle.

<figure markdown="span">
  ![Three overlapping circles labelled statistics, science methods and computing, with data science where all three meet](../images/skills/data-science/data-science-venn.svg)
  <figcaption>Data science is where statistics, scientific methods and computing meet.</figcaption>
</figure>

<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/oMBE2TeH2no?rel=0" title="What is Data Science? (cartoonbase)" loading="lazy" allowfullscreen></iframe></div>

<p class="video-caption">🎥 <strong>What is Data Science?</strong> (cartoonbase; 2:00)</p>

## Where does scientific data come from?

Scientists collect data themselves, and they also use data collected by others. These are some of the sources:

| Source | Examples |
| --- | --- |
| **Their own experiments** | Measurements made with thermometers, balances, meters and cameras |
| **Sensors and instruments** | Weather stations, satellites, telescopes, seismometers, tide gauges |
| **Surveys and field studies** | Counting animals in a habitat, asking people questions |
| **Public databases** | Bureau of Meteorology (weather and climate), Australian Bureau of Statistics (population and health), Atlas of Living Australia (where plants and animals have been seen), NASA (space and Earth observation) |
| **Published research** | Science journals and reports from organisations such as CSIRO |

Data is used for many things: forecasting the weather, tracking how a disease spreads, finding where an endangered species lives, planning where to build a bridge, and even working out the best tactics in sport.

!!! tip "Check the source"
    Not all data is equally trustworthy. Ask who collected it, how they collected it, when, and whether anyone else has checked it. The [five questions to ask about any claim](problem-solving.md#five-questions-to-ask-about-any-claim) work for data too.

## Finding information in different sources

Scientists get information from many kinds of source. Each one needs a slightly different reading skill.

| Source | How to get the information out |
| --- | --- |
| **Text** | Read the title and headings first. Look for key words, then read the parts that answer your question. |
| **Diagram** | Read the title and labels. Follow arrows to see what moves or changes. |
| **Flow chart** | Start at the first box and follow the arrows. A diamond is a question: take the path that matches your answer. |
| **Table** | Read the column headings and units first. Then run your finger along the row you need. |
| **Database** | Each row is one record and each column is one type of information. You can **sort** (put in order) and **filter** (show only the rows you want). |
| **Graph** | Read the title, then the axes and units. Look for the trend before you read single values. |
| **Video or audio** | Check who made it and why. Note down the key points and any numbers. Look for a second source. |

## Safe use of data online: your digital footprint

Every time you use an app, search the internet, post a photo or play an online game, you leave a trail of data behind. This is your **digital footprint**.

<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/ixxb4BWCBwY?rel=0" title="What Is a Digital Footprint? (Common Sense Education)" loading="lazy" allowfullscreen></iframe></div>

<p class="video-caption">🎥 <strong>What Is a Digital Footprint?</strong> (Common Sense Education; 2:11)</p>

There are two kinds:

- **Active footprint:** data you share on purpose, such as posts, messages, photos and forms you fill in.
- **Passive footprint:** data collected about you without you typing it, such as your location, which sites you visit and how long you look at a video.

Companies and scientists can use large amounts of this data to find patterns. That can be useful, but your data is also **personal**, and it can last a very long time. To engage safely with digital systems:

- Think before you post. Once something is online, you may not be able to get it back.
- Keep personal details private: full name, address, school, phone number and passwords.
- Use strong, different passwords and keep them secret.
- Check the privacy settings on your accounts.
- Only download from places you trust, and ask a trusted adult if something seems wrong.
- If you collect data about other people, such as a survey, ask for permission and do not record names unless you need them.

## Asking questions that data can answer

In [Proposing](proposing.md) you learned to ask a testable question. A **data question** goes one step further: it names something you can **measure or count**, and it compares **groups, times or places**.

| Hard to answer with data | Better data question |
| --- | --- |
| Is sleep good for you? | Do students who sleep more than 8 hours get higher marks on a maths quiz than students who sleep less? |
| Is the weather getting worse? | How has the number of days over 35 °C each year changed in my town over the last 30 years? |
| Do birds like my garden? | How many bird species are seen in each part of the school grounds? |

A good data question tells you what data to collect, and where to find it.

## How good is my data? Mean, range and outliers

You should always repeat a test. But then you have lots of numbers! These three tools help you to make sense of them. (There is more help with means and graphs on the [Processing](processing.md) page.)

- The **mean** (average) is one number that stands for them all. **Add them up, then divide by how many there are.**
- The **range** tells you how spread out they are. **Biggest take away smallest.** A small range means that your results are **reliable**.
- An **outlier** is a result that is far away from all the others. It's often caused by a mistake.

<figure markdown="span">
  ![Dot plots: Group A results close together 20 to 24, Group B spread from 12 to 32. Both have a mean of 22](../images/skills/data-science/mean-and-range.svg)
  <figcaption>Both groups got the same mean. Which group would you trust more?</figcaption>
</figure>

!!! tip "Picture it: two basketball players"
    Two players both score a mean of 10 points a game. Ava scores 9, 10 or 11 every time. Ben scores 0 one week and 20 the next. If you need someone to score 10 tonight, you pick Ava. Her **range** is small, so you can **rely** on her.

???+ example "Worked examples: mean, range and outliers"

    === "1. Follow: three trials"

        **Question:** A toy car takes 4 s, 5 s and 6 s to roll down a ramp. Find the mean and the range.

        1. **Add them up:** 4 + 5 + 6 = 15
        2. **Divide by how many there are:** 15 ÷ 3 = 5. The mean is 5 s.
        3. **Range = biggest − smallest:** 6 − 4 = 2 s

        **Answer:** Mean 5 s, range 2 s

    === "2. Less help: who is more reliable?"

        **Question:** Group 1 measured 30, 31 and 32 cm. Group 2 measured 25, 31 and 37 cm. Whose results are more reliable?

        - Both means are 31 cm.
        - Range: Group 1 is 2 cm. Group 2 is 12 cm.

        **Answer:** Group 1, because its range is smaller.

    === "3. Your turn: an odd result"

        **Question:** A student times a pendulum: 12 s, 13 s, 12 s, 27 s, 11 s. Which one is the outlier? Find the mean with it and without it.

        **Step 1.** Which result doesn't fit?

        ??? success "Check step 1"
            **27 s**. All the others are between 11 and 13 s.

        **Step 2.** Find the mean of all five.

        ??? success "Check step 2"
            12 + 13 + 12 + 27 + 11 = 75. 75 ÷ 5 = **15 s**

        **Step 3.** Find the mean without the outlier.

        ??? success "Check step 3"
            12 + 13 + 12 + 11 = 48. 48 ÷ 4 = **12 s**

        **Step 4.** Which mean is better? What should the student do?

        ??? success "Check step 4"
            **12 s**, because it's close to most of the results. The student should say that they left out 27 s and why (perhaps they counted extra swings), and then repeat that trial.

!!! misconception "Common mix-up"
    **Wrong idea:** I can delete any result that I don't like.

    **Actually:** Leave out a result only if you have a **good reason**, and always say that you did it. Sometimes the odd result is the most interesting one!

## What is a scientific model?

A **scientific model** is a **representation** of an object, system or idea. It is built from **data and observations**, and it is simpler than the real thing so we can understand it, explain it or make predictions about it.

!!! misconception "Common mix-up"
    **Wrong idea:** A model is a perfect copy of the real thing.

    **Actually:** A model leaves some things out on purpose, so that it is simpler to use. A map does not show every blade of grass. Every model has **limitations**, and scientists keep improving them.

### Types of models

<figure markdown="span">
  ![Five cards showing the types of model: physical, diagram, mathematical, analogy and computer](../images/skills/data-science/types-of-models.svg)
  <figcaption>Scientists use many different types of model.</figcaption>
</figure>

| Type | What it is | Example |
| --- | --- | --- |
| **Physical** | A 3D object you can hold or look at | A globe, or a model of a cell |
| **Diagram** | A labelled picture or flow chart | A food web, or the [rock cycle](../earth-and-space/rock-cycle.md) |
| **Mathematical** | Equations and graphs | The [weight equation](../physics/forces.md) \( F = m \times g \) |
| **Analogy** | Compares an idea to something familiar | The trampoline model of gravity |
| **Computer** | A simulation that follows rules and lets you change variables | A weather forecast or a PhET simulation |

<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/PxQH85RwgOE?rel=0" title="Scientific Models | Use of Models (QuickTalk)" loading="lazy" allowfullscreen></iframe></div>

<p class="video-caption">🎥 <strong>Scientific Models | Use of Models</strong> (QuickTalk; 2:34)</p>

### Analysing a model

You can **analyse** a model to find the data and trends in it, and then use it to make a **prediction**. The solubility graph from [Mixtures](../chemistry/mixtures.md) is a mathematical model.

<figure markdown="span">
  ![A line graph: the mass of sugar that dissolves in 100 grams of water rises as temperature goes up, while salt stays about the same](../images/chemistry/mixtures/solubility-temperature.svg)
  <figcaption>A graph is a model of how solubility changes with temperature.</figcaption>
</figure>

1. **Identify the data:** the graph shows how many grams dissolve in 100 g of water at each temperature.
2. **Describe the trend:** sugar's solubility rises steeply with temperature, while salt's barely changes.
3. **Make a prediction:** at a temperature between two measured points, you can read the value from the line. The model predicts that more sugar will dissolve in hot water than in cold water.
4. **Check the limits:** the model is only based on data between 0 °C and 100 °C. You cannot trust it outside that range.

### Strengths and limits

Every model is good at some things and bad at others. Ask yourself two questions: "What does it show well?" and "What does it leave out or get wrong?"

| Model | Shows well | Leaves out or gets wrong |
| --- | --- | --- |
| **A globe** | The shape of Earth, where the countries are | The inside of Earth, clouds, how big it really is |
| **A plastic model of the heart** | The chambers and the valves | It doesn't beat, and it has no blood |
| **Balls for particles** | How particles are arranged in a solid, liquid and gas | Real particles aren't hard balls and don't have colours |
| **A weather app** | The likely weather for the next few days | It's less and less reliable after about a week |

???+ example "Worked examples: judging a model"

    === "1. Follow: a model volcano"

        **Question:** You make a volcano from clay, vinegar and bicarb soda. How good is this model?

        1. **What does it show well?** The shape, and that something comes out of the top and flows down.
        2. **What does it get wrong?** The "lava" is a cold, bubbly liquid. It's made by a chemical reaction. Real lava is melted rock from deep underground.

        **Answer:** It's good for the shape and the flow, but not for **why** volcanoes erupt.

    === "2. Less help: a map or a globe?"

        **Question:** Which is better for planning a walk to school: a street map or a globe?

        - The street map. It shows the small details that you need. A globe shows the whole Earth, so your street is far too small to see.
        - The best model depends on the **purpose**.

    === "3. Your turn: a graph of a plant"

        **Question:** A plant was 2 cm tall in week 1, 4 cm in week 2, 6 cm in week 3 and 8 cm in week 4. Use this as a model. How tall will it be in week 6? In week 200?

        **Step 1.** What is the trend?

        ??? success "Check step 1"
            It grows **2 cm every week**.

        **Step 2.** Predict its height in week 6.

        ??? success "Check step 2"
            8 + 2 + 2 = **12 cm**

        **Step 3.** What does the model say for week 200? Is this sensible?

        ??? success "Check step 3"
            2 × 200 = 400 cm, or **4 metres**! That isn't sensible. Plants stop growing. The model works only **near** the data that it was made from.

### Computer models

A **computer model** uses a set of rules and a lot of data to **simulate** something. The big advantage is that you can **change the variables** and see what happens, without running a real experiment. This is useful when the real thing is too big, too slow, too dangerous or too expensive to test.

- Weather forecasters feed in current measurements from satellites and weather stations, and the model predicts the next few days.
- Climate scientists run a model many times with different amounts of greenhouse gas.
- Engineers test how a bridge copes with an earthquake without building it first.

A computer model is only as good as the **data** and **rules** put into it. Scientists test their models by checking whether they predict things that really happened.

<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/UIFUljuaUQo?rel=0" title="How do climate models work? (Met Office - Science and Services)" loading="lazy" allowfullscreen></iframe></div>

<p class="video-caption">🎥 <strong>How do climate models work?</strong> (Met Office - Science and Services; 1:34)</p>

## From model to theory

Scientists build models from **data and observations**: measurements, photographs, samples, surveys and records from earlier scientists. Models then lead to **predictions**, which are tested with **new** observations.

<figure markdown="span">
  ![A cycle: observe, build a model, make predictions, test. A model that passes many tests over a long time becomes a theory](../images/skills/data-science/model-to-theory.svg)
  <figcaption>How a model becomes a theory.</figcaption>
</figure>

1. **Observe:** collect data and observations.
2. **Build a model:** make an explanation that fits the data.
3. **Make predictions:** work out what should happen if the model is right.
4. **Test:** do new experiments or observations. If the results match the predictions, we gain confidence in the model. If they do not, the model is changed or replaced.

When a model has been tested many times, by many scientists, and keeps working, it can become part of a **scientific theory**. A theory is not the final word. It can still change if new evidence turns up. You can read more about theories on the [How science works](how-science-works.md#theories-and-laws) page.

!!! info "Example: the model of the atom"
    The model of the atom has changed many times as scientists collected new data. Each new model explained everything the old model did, plus something it could not. See [atomic models](../chemistry/atoms-and-elements.md) on the Chemistry pages.

## Test yourself

There is one question for each level of the topic [rubric](../resources/rubrics.md). Try each one before you open its answer. The [workbook](../resources/workbooks.md) has more.

1. **Emerging.** Name three types of model that scientists use.

    ??? success "Answer 1"
        Any three of: **physical**, **diagram**, **mathematical**, **analogy**, **computer**.

2. **Developing.** Find the mean and the range of these results: 8 s, 10 s, 12 s.

    ??? success "Answer 2"
        Mean: 30 ÷ 3 = **10 s**. Range: 12 − 8 = **4 s**.

3. **Competent.** Explain why scientists use computer models to study climate.

    ??? success "Answer 3"
        They can't do an experiment on the whole Earth. In a computer model, they can **change one variable**, such as carbon dioxide, and see what might happen over 100 years, quickly and safely.

4. **Proficient.** Two groups measured the same thing. Group A got 14, 15 and 16. Group B got 9, 15 and 21. Which group's data is more reliable? Justify your answer.

    ??? success "Answer 4"
        **Group A.** Both means are 15, but the range of Group A is only 2, and the range of Group B is 12. A smaller range means that the results agree with each other.

5. **Mastery.** An app asks for your name, birthday, location and contacts so that you can play a free game. Evaluate whether you should agree.

    ??? success "Answer 5"
        A game doesn't need this data to work, so ask **why** the company wants it. It could sell the data or show you ads, or it could be stolen. The benefit is a free game. The risk is that people learn who you are and where you live, and you can't take it back. It's safer to say no, or to turn off location and contacts.

## Key words

| Term | Meaning |
| --- | --- |
| Data | Information collected from observations and measurements |
| Mean | The average: add up the values, then divide by how many there are. |
| Range (of data) | The biggest value take away the smallest value. |
| Outlier | A result that is far away from all the others. |
| Data science | Using statistics, scientific methods and computing to find patterns in data |
| Algorithm | A set of step-by-step instructions that a computer follows |
| Database | An organised collection of data that you can sort and filter |
| Digital footprint | The trail of data you leave behind when you use digital systems |
| Model | A simplified representation of something, based on data and observations |
| Simulation | A computer model that imitates how something behaves |
| Prediction | A statement about what will happen, made using a model or a hypothesis |
| Theory | A well-tested explanation that has been supported by many experiments and observations |
