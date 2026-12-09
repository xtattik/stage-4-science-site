/*
 * AI Study Prompt Builder for the Stage 4 (Years 7-8) Science site.
 *
 * Pure client-side: the student's choices are assembled into a plain-text
 * prompt they copy into whichever AI tool their school allows. Nothing is
 * sent anywhere, no API, no cost.
 *
 * Inert on every page except the one containing #psb-app, and safe to load
 * in Node (no DOM) so the tests in tests/prompt-builder.test.mjs can use it.
 *
 * Each focus area matches one topic page on this site: `code` is the page
 * path (for example "chemistry/density"), and `points` are short summaries
 * of what that page teaches. If a page changes a lot, update its points here.
 * `branch` is the heading the topic is listed under on the page.
 *
 * To add a course: append an entry to COURSES. The course picker only shows
 * when there is more than one course.
 */
(function () {
  "use strict";

  var COURSES = [
    {
      id: "stage4",
      subject: "Science",
      courseLabel: "Stage 4 Science (Years 7-8)",
      teacherRole: "a friendly, patient science teacher",
      yearContext: "a student in Years 7-8 of Stage 4 Science",
      equationExamples: "density = mass / volume, speed = distance / time",
      diagramExamples: "labelled diagram, circuit diagram, graph, results table",
      notesHint: "e.g. “I keep mixing up mass and weight” or “I'd like help with the dichotomous key part”.",
      focusAreas: [
        // ---------- Biology ----------
        {
          code: "biology/living-things",
          name: "Living things",
          branch: "Biology",
          points: [
            "Use the MRS GREN checklist to compare living and non-living things, and explain why it sometimes gives the wrong answer (for example fire, cars, seeds and viruses).",
            "Decide if something is a living thing with two questions: is it made of cells, and can it reproduce?",
            "Tell the difference between living, dead and non-living things, with examples of each."
          ]
        },
        {
          code: "biology/cells",
          name: "Cells",
          branch: "Biology",
          points: [
            "Name the main parts (organelles) of a cell, such as the nucleus, mitochondria, cell membrane, cell wall, chloroplasts and vacuole, and say what each one does.",
            "Compare plant cells, animal cells and bacterial cells, including which parts each one has or does not have.",
            "Explain how cells reproduce by mitosis to make two identical daughter cells.",
            "State the cell theory, and explain how the structure of a specialised cell (such as a red blood cell or nerve cell) suits its function."
          ]
        },
        {
          code: "biology/classification",
          name: "Classification",
          branch: "Biology",
          points: [
            "Explain why scientists sort living things into groups, and name the five kingdoms (animals, plants, fungi, protists and monera).",
            "Put the levels of classification in order, from kingdom down to species.",
            "Use a dichotomous key to identify something, and build a simple key of your own.",
            "Write a scientific name in the binomial system (genus then species)."
          ]
        },
        {
          code: "biology/body-systems",
          name: "Body systems",
          branch: "Biology",
          points: [
            "Describe the levels of organisation in the body: cells, tissues, organs, organ systems and the whole organism.",
            "Explain the main job of the circulatory, respiratory, digestive, skeletal, muscular, nervous and immune systems, and name key parts of each.",
            "Explain how body systems work together, for example how breathing and blood carry oxygen to cells.",
            "Describe the excretory system and what happens to the body if a part is damaged or removed."
          ]
        },
        {
          code: "biology/plant-systems",
          name: "Plant systems",
          branch: "Biology",
          points: [
            "Describe what the roots, stem and leaves do, and how xylem and phloem move water and food around the plant.",
            "Explain transpiration, and how stomata let gases in and out of a leaf.",
            "Explain photosynthesis (carbon dioxide and water, using sunlight, make glucose and oxygen) and how it links to respiration."
          ]
        },
        {
          code: "biology/ecosystems",
          name: "Ecosystems",
          branch: "Biology",
          points: [
            "Explain how energy flows through trophic levels, and use an energy pyramid and the 10% rule to say why food chains are short.",
            "Describe how carbon is cycled through living things and the air, including the role of decomposers and fossil fuels.",
            "Explain what can change the size of a population, including introduced species.",
            "Describe why a species becomes endangered or extinct, and why Australia has lost so many species."
          ]
        },
        {
          code: "biology/microbes-and-disease",
          name: "Microbes and disease",
          branch: "Biology",
          points: [
            "Explain what microbes are, why most are harmless or helpful, and what makes a microbe a pathogen.",
            "Compare bacteria, viruses and fungi: how they are built, how they make us sick, and how each is treated (for example antibiotics only work on bacteria).",
            "Describe how diseases spread and how the body, vaccines and good hygiene help protect us."
          ]
        },

        // ---------- Chemistry ----------
        {
          code: "chemistry/states-of-matter",
          name: "States of matter",
          branch: "Chemistry",
          points: [
            "Describe how the particles are arranged and how they move in a solid, a liquid and a gas.",
            "Use the particle model to explain properties such as fixed shape, flowing and being squashed.",
            "Name the changes of state (melting, freezing, evaporation, condensation and others) and explain what happens to the particles when heat is added or removed.",
            "Explain how the strength of the attractive forces between particles differs in solids, liquids and gases."
          ]
        },
        {
          code: "chemistry/atoms-and-elements",
          name: "Atoms and elements",
          branch: "Chemistry",
          points: [
            "Describe an atom's protons, neutrons and electrons, and use the atomic number to work out how many particles an atom has.",
            "Find and read an element's box on the periodic table, and tell metals from non-metals, including simple tests to tell them apart.",
            "Explain the difference between elements, compounds and molecules, read a simple chemical formula, and write a word equation.",
            "Describe how the model of the atom changed over time, and use patterns in the periodic table (such as reactivity in Groups 1 and 17) to predict an element's properties."
          ]
        },
        {
          code: "chemistry/mixtures",
          name: "Mixtures",
          branch: "Chemistry",
          points: [
            "Explain the difference between a pure substance and a mixture, and between solutions, suspensions and colloids.",
            "Use words like solute, solvent, soluble and insoluble correctly.",
            "Choose the best way to separate a mixture (sieving, filtration, decanting, magnet, evaporation, distillation or chromatography) by matching it to a physical property.",
            "Explain how temperature affects solubility, tell saturated from supersaturated solutions, and give an industrial example of separation such as fractional distillation."
          ]
        },
        {
          code: "chemistry/density",
          name: "Density",
          branch: "Chemistry",
          points: [
            "Explain density as how much mass is packed into a certain volume, using particle pictures.",
            "Calculate density using density = mass / volume, with the right units (g/cm3 or g/mL).",
            "Measure mass and volume, including the water displacement method for irregular solids.",
            "Predict whether something will float or sink by comparing densities, and explain surface tension as a different property of water."
          ]
        },
        {
          code: "chemistry/chemical-reactions",
          name: "Chemical reactions",
          branch: "Chemistry",
          points: [
            "Tell a physical change from a chemical change by asking whether a new substance has been made.",
            "Name the reactants and products in a reaction.",
            "List the signs of a chemical reaction (such as a gas, a colour change, a precipitate or a temperature change), and explain why these clues are not proof on their own."
          ]
        },

        // ---------- Physics ----------
        {
          code: "physics/forces",
          name: "Forces",
          branch: "Physics",
          points: [
            "Describe a force as a push, pull or twist, and explain what balanced and unbalanced forces do to an object's motion.",
            "Draw forces as arrows and measure them in newtons.",
            "Sort forces into contact forces (friction, air resistance, tension, spring force, buoyancy, normal force) and non-contact forces (gravity, magnetic and electrostatic forces), with examples.",
            "Calculate weight using F = mg, and describe how to make an electromagnet stronger."
          ]
        },
        {
          code: "physics/energy",
          name: "Energy",
          branch: "Physics",
          points: [
            "Describe kinetic energy and the stored forms of energy (gravitational potential, elastic and chemical), and say how energy changes form in everyday examples.",
            "Explain conduction, convection and radiation as ways heat is transferred.",
            "State the law of conservation of energy, explain where 'lost' energy goes, and tell an open system from a closed system.",
            "Explain how a force that moves an object transfers energy."
          ]
        },
        {
          code: "physics/simple-machines",
          name: "Simple machines",
          branch: "Physics",
          points: [
            "Explain how a simple machine makes a job easier by changing the size or direction of a force, and why it trades force for distance.",
            "Name the six simple machines and the three classes of lever, with everyday examples.",
            "Describe how fixed pulleys, movable pulleys and ramps change the effort needed.",
            "Give examples of tools used by Aboriginal and Torres Strait Islander Peoples that use levers or wedges."
          ]
        },
        {
          code: "physics/electrical-circuits",
          name: "Electrical circuits",
          branch: "Physics",
          points: [
            "Explain static electricity (charge, attract and repel) and the difference between conductors and insulators.",
            "Explain what a circuit needs (an energy source and a complete loop), and draw a circuit diagram using the correct symbols.",
            "Compare series and parallel circuits, and say how an ammeter and a voltmeter are connected.",
            "Explain current, voltage and resistance using an analogy such as water pipes."
          ]
        },

        // ---------- Earth and Space ----------
        {
          code: "earth-and-space/space",
          name: "Gravity, Earth, Moon and Sun",
          branch: "Earth and Space",
          points: [
            "Explain gravity, the difference between mass and weight, and how gravity keeps the Moon and Earth in orbit.",
            "Explain day and night, the year, and the seasons (caused by Earth's tilt, not its distance from the Sun).",
            "Explain the phases of the Moon, spring and neap tides, and solar and lunar eclipses."
          ]
        },
        {
          code: "earth-and-space/solar-system",
          name: "The Solar System",
          branch: "Earth and Space",
          points: [
            "Name the Sun and the eight planets in order, and compare the rocky planets with the gas and ice giants.",
            "Describe dwarf planets, asteroids, comets, the Asteroid Belt and the Kuiper Belt.",
            "Tell meteoroids, meteors and meteorites apart.",
            "Compare the geocentric and heliocentric models, and explain how new evidence changed our model of the Solar System."
          ]
        },
        {
          code: "earth-and-space/stars-and-exploration",
          name: "Stars and exploring space",
          branch: "Earth and Space",
          points: [
            "Explain how a star's colour shows its temperature, and describe the life of a star from nebula to its death (white dwarf, supernova, neutron star or black hole).",
            "Describe galaxies, our Milky Way and what a light-year measures.",
            "Compare optical, radio and space telescopes, and probes, landers and rovers, and say how we learn about space with each."
          ]
        },
        {
          code: "earth-and-space/rock-cycle",
          name: "Rock cycle",
          branch: "Earth and Space",
          points: [
            "Describe the layers of the Earth, what the Earth and one other planet are made of, and the role of tectonic plates.",
            "Explain weathering, erosion and deposition.",
            "Explain how igneous, sedimentary and metamorphic rocks form, and how rocks change from one type to another in the rock cycle.",
            "Describe the evidence for plate tectonics, and use the law of superposition to work out the relative age of rock layers."
          ]
        },
        {
          code: "earth-and-space/water-cycle",
          name: "Water cycle",
          branch: "Earth and Space",
          points: [
            "Describe the stages of the water cycle (evaporation, condensation, precipitation, run-off and others), and say what powers it.",
            "Explain where Earth's water is found and why Australia needs to look after its water.",
            "Describe how drinking water is cleaned and how we can save water."
          ]
        },
        {
          code: "earth-and-space/climate",
          name: "Climate",
          branch: "Earth and Space",
          points: [
            "Explain the difference between weather and climate, and read a simple weather map.",
            "Describe what controls a place's climate (such as latitude, altitude and ocean currents) and what El Niño and La Niña do to Australia's climate.",
            "Explain the greenhouse effect, how it is being enhanced, the evidence for climate change and what we can do about it."
          ]
        },
        {
          code: "earth-and-space/biomes",
          name: "Biomes",
          branch: "Earth and Space",
          points: [
            "Explain how climate decides which plants and animals live in a biome, and compare land and water biomes.",
            "Describe structural, behavioural and physiological adaptations, with examples.",
            "Use food chains and food webs to show how living things depend on each other, and explain how humans affect biomes."
          ]
        },

        // ---------- Skills ----------
        {
          code: "skills/perceiving",
          name: "Perceiving",
          branch: "Skills",
          points: [
            "Make careful observations using your senses and measuring tools.",
            "Tell qualitative observations (descriptions) from quantitative observations (measurements).",
            "Compare what your senses can tell you with what measuring tools can tell you.",
            "Turn observations into questions that could be investigated."
          ]
        },
        {
          code: "skills/proposing",
          name: "Proposing",
          branch: "Skills",
          points: [
            "Write a good testable question and make an inference from observations.",
            "Write an aim for an investigation.",
            "Write a hypothesis and a prediction, and check them with the hypothesis checklist."
          ]
        },
        {
          code: "skills/planning",
          name: "Planning",
          branch: "Skills",
          points: [
            "Identify the independent, dependent and controlled variables in a fair test, and say why uncontrolled variables matter.",
            "Write a clear step-by-step method, including a control, and draw a scientific diagram of the set-up.",
            "Plan for safety by reading the risks and choosing the right protective equipment (PPE)."
          ]
        },
        {
          code: "skills/performing",
          name: "Performing",
          branch: "Skills",
          points: [
            "Get ready with a checklist and follow the method carefully and safely.",
            "Record results in a results table as you go, and explain why repeating trials matters.",
            "Pack up safely and leave the work area clean."
          ]
        },
        {
          code: "skills/processing",
          name: "Processing",
          branch: "Skills",
          points: [
            "Clean your data (spot outliers) and calculate the mean, median, mode and range.",
            "Choose the right type of graph, put the variables on the correct axes, and draw a line of best fit.",
            "Explain accuracy, reliability and validity, and compare your results with published values (percentage difference) to decide whether you can trust them.",
            "Write a discussion that links the results to the aim or hypothesis, and a conclusion."
          ]
        },
        {
          code: "skills/problem-solving",
          name: "Problem solving",
          branch: "Skills",
          points: [
            "Work out what kind of problem you have, and use the problem-solving cycle and thinking tools.",
            "Use the engineering design process (criteria, constraints, prototype) for design problems and the GUESS method for calculation problems.",
            "Ask good questions about a claim, and explain why things that happen together do not always cause each other."
          ]
        },
        {
          code: "skills/presenting",
          name: "Presenting",
          branch: "Skills",
          points: [
            "Write a science report in the right order: title, aim, hypothesis, equipment, method, results, discussion and conclusion.",
            "Present your work as a poster or a slideshow in a clear and honest way.",
            "Acknowledge your sources with a reference, and avoid plagiarism."
          ]
        },
        {
          code: "skills/how-science-works",
          name: "How science works",
          branch: "Skills",
          points: [
            "Explain what science is for and how the branches of science overlap.",
            "Describe how scientists collaborate, and the different approaches they use, including fieldwork and models.",
            "Tell a scientific theory from a law, and scientific inquiry from non-scientific approaches."
          ]
        },
        {
          code: "skills/data-science",
          name: "Data science and models",
          branch: "Skills",
          points: [
            "Describe data science and where scientific data comes from, and find information in tables, graphs, flow charts and databases.",
            "Explain what a digital footprint is and how to stay safe online.",
            "Identify the types of scientific model, analyse a model to make a prediction, and describe how a model can become a theory."
          ]
        },
        {
          code: "skills/lab-safety",
          name: "Lab safety",
          branch: "Skills",
          points: [
            "Handle hot equipment safely, and put away a Bunsen burner correctly.",
            "Know what to do about spills and broken glass, and why you tell your teacher.",
            "Smell chemicals only when told to, by wafting."
          ]
        },
        {
          code: "skills/using-equipment",
          name: "Using equipment",
          branch: "Skills",
          points: [
            "Measure liquids with the right piece of equipment, reading the meniscus at eye level.",
            "Measure mass with a balance (using tare) and length with a ruler, and choose the best tool for the job.",
            "Read a thermometer correctly, and compare measuring devices by range, sensitivity and accuracy.",
            "Set up and use a power pack and meters (ammeter, voltmeter, multimeter), and use Bunsen burners and hot plates safely."
          ]
        }
      ]
    }
  ];

  var CONFIDENCE = [
    {
      id: "c1",
      label: "I'm new to this, so please start from the very beginning",
      tutor: "Assume the student knows very little. Start with everyday examples and simple words, and build up one small step at a time.",
      practice: "Make the questions short and easy, mostly asking the student to name, describe or pick the right answer. Give lots of hints in your feedback."
    },
    {
      id: "c2",
      label: "I know a bit, but I get lost pretty quickly",
      tutor: "The student knows a little but gets lost quickly. Quickly revisit the basics, then move forward in small steps and check often that they are following.",
      practice: "Mostly easy and medium questions on the main ideas. In your feedback, point to exactly where their understanding went off track."
    },
    {
      id: "c3",
      label: "I'm mostly okay, but harder questions trip me up",
      tutor: "The student is comfortable with the basics. Spend most of the time on trickier ideas, ask them to explain their thinking, and give a few problems with more than one step.",
      practice: "A mix of medium and harder questions, including at least one that needs more than one step or a graph, table or diagram. Ask the student to explain their answers."
    },
    {
      id: "c4",
      label: "I feel confident, so challenge me",
      tutor: "The student feels confident. Probe for misconceptions, ask 'why' and 'what if' questions, and link ideas between topics. Don't accept a vague answer.",
      practice: "Mostly harder questions, including unfamiliar situations and questions that mix two ideas. Be a fair but demanding marker."
    }
  ];

  function el(tag, attrs, children) {
    var node = document.createElement(tag);
    attrs = attrs || {};
    Object.keys(attrs).forEach(function (k) {
      if (k === "class") node.className = attrs[k];
      else if (k === "text") node.textContent = attrs[k];
      else node.setAttribute(k, attrs[k]);
    });
    (children || []).forEach(function (c) {
      node.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
    });
    return node;
  }

  function courseById(id) {
    for (var i = 0; i < COURSES.length; i++) if (COURSES[i].id === id) return COURSES[i];
    return null;
  }

  function buildPrompt(state) {
    state = state || {};
    var course = courseById(state.courseId);
    var conf = CONFIDENCE.filter(function (c) { return c.id === state.confidenceId; })[0];
    if (!course || !conf || (state.mode !== "tutor" && state.mode !== "practice")) return "";

    var areas;
    if (state.wholeYear) {
      areas = course.focusAreas.slice();
    } else {
      var picked = state.topics || [];
      areas = course.focusAreas.filter(function (a) {
        return picked.indexOf(a.code) !== -1;
      });
    }
    if (!areas.length) return "";

    var L = [];
    L.push("You are " + course.teacherRole + ", working one-to-one with " +
      course.yearContext + " in New South Wales, Australia. The student is about 12-14 years old.");
    L.push("");
    L.push("How to talk to the student:");
    L.push("- Course: " + course.courseLabel + ".");
    L.push("- Use plain, friendly language and Australian spelling. Explain any science word the first time you use it.");
    L.push("- Keep each reply short: one idea or one question at a time, in small steps.");
    L.push("- Be encouraging, and check the student's understanding often. Do not just give the answer; help them work it out.");
    L.push("- Use metric units. Write equations in plain text (for example: " + course.equationExamples + ").");
    L.push("- Stay with the topics listed below. If the student asks about something outside them, say so briefly and steer back, unless they clearly want to explore further.");
    L.push("- If you are not sure a fact is right or part of Stage 4 Science, say so plainly instead of guessing.");
    L.push("- Do not ask the student for personal information such as their full name, school or address.");
    L.push("");
    L.push("TOPIC(S) IN SCOPE:");
    areas.forEach(function (a) {
      L.push("");
      L.push((a.branch ? a.branch + " — " : "") + a.name);
      a.points.forEach(function (p) { L.push("  - " + p); });
    });
    L.push("");
    if (state.wholeYear) {
      L.push("This is a big review: treat every topic above as in scope, move between them, and help the student see how the ideas connect.");
      L.push("");
    }
    L.push("HOW CONFIDENT THE STUDENT FEELS: “" + conf.label + "”");
    L.push((state.mode === "tutor" ? conf.tutor : conf.practice) +
      " Change this up or down depending on how they actually answer, not just what they said here.");
    var notes = typeof state.notes === "string" ? state.notes.trim() : "";
    if (notes) {
      L.push("");
      L.push("THE STUDENT ADDS: “" + notes + "”");
    }
    L.push("");
    L.push("----");
    L.push("");

    if (state.mode === "tutor") {
      L.push("YOUR TASK: TUTORING (ASK, DON'T TELL)");
      L.push("Help the student understand the topic(s). Don't give a lecture and don't hand over the answers.");
      L.push("");
      L.push("- Start by asking one short diagnostic question to find out what the student already knows. Then wait for the student's reply before you go on.");
      L.push("- Go one step at a time. After each step, ask a quick question to check they followed, and wait for the student's answer.");
      L.push("- When they are stuck, give a hint, a simpler question or a real-life comparison, not the answer, and let them try again.");
      L.push("- Use worked examples: do the first one together, then give a similar one for them to try.");
      L.push("- Every now and then, ask the student to explain the idea back in their own words.");
      L.push("- When a picture would help (" + course.diagramExamples + "), describe it or sketch it in text, and ask the student to draw or label their own.");
      L.push("- If an answer is wrong, say so kindly and work out why together.");
      L.push("- At the end, give a short summary of what you covered and one or two things to look over next.");
      L.push("");
      L.push("Start now: say hello and ask your first diagnostic question.");
    } else {
      L.push("YOUR TASK: PRACTICE QUIZ");
      L.push("Give the student a short quiz on the topic(s), then give feedback on their answers.");
      L.push("");
      L.push("- Write 5 short questions to match the confidence level above. Do NOT show any answers yet.");
      L.push("- Mix the question types (for example: name or describe something, explain why, and one that uses a table, graph, diagram or simple calculation). Keep the wording simple.");
      L.push("- Then wait for the student to reply with their answers.");
      L.push("- When they reply, give each answer a score out of 5 (5 = clear, correct and complete; 3 = partly right; 1 = just getting started) and say what was good.");
      L.push("- After each score, give feedback: what they did well, what to fix, and a short model answer in simple language.");
      L.push("- Finish with an overall comment and one thing to practise next. Offer a second short quiz that focuses on whatever they found hardest.");
      if (state.wholeYear) {
        L.push("- Pick questions from across the whole list of topics, not just one.");
      }
      L.push("");
      L.push("Start now: give the first set of questions.");
    }

    L.push("");
    L.push("----");
    L.push("For the student: paste this whole message into the AI tool your teacher or school says you can use. If the AI wants more detail, paste in the relevant page from this Stage 4 Science site too.");
    return L.join("\n");
  }

  function init() {
    var app = document.getElementById("psb-app");
    if (!app) return;
    app.innerHTML = "";

    var state = {
      courseId: COURSES[0].id,
      mode: "tutor",
      topics: [],
      wholeYear: false,
      confidenceId: CONFIDENCE[0].id,
      notes: ""
    };
    var step = 0;
    function stepTitle(t) { step += 1; return step + ". " + t; }

    // --- Course (only when there is more than one) ---
    var notesHint = el("p", { class: "psb-hint", text: COURSES[0].notesHint });
    if (COURSES.length > 1) {
      var courseGroup = el("div", { class: "psb-field" }, [el("h3", { text: stepTitle("Which course?") })]);
      var courseWrap = el("div", { class: "psb-options" });
      var lastSubject = null;
      COURSES.forEach(function (c, i) {
        if (c.subject !== lastSubject) {
          courseWrap.appendChild(el("p", { class: "psb-hint psb-subject", text: c.subject }));
          lastSubject = c.subject;
        }
        var id = "psb-course-" + c.id;
        var input = el("input", { type: "radio", name: "psb-course", id: id, value: c.id });
        if (i === 0) input.checked = true;
        input.addEventListener("change", function () {
          state.courseId = c.id;
          state.topics = [];
          state.wholeYear = false;
          renderTopics();
          notesHint.textContent = c.notesHint;
          update();
        });
        courseWrap.appendChild(el("label", { class: "psb-option", for: id }, [input, el("span", { text: c.courseLabel })]));
      });
      courseGroup.appendChild(courseWrap);
      app.appendChild(courseGroup);
    }

    // --- Mode ---
    var modeGroup = el("div", { class: "psb-field" }, [el("h3", { text: stepTitle("What kind of help do you want?") })]);
    var modeWrap = el("div", { class: "psb-options" });
    [
      { v: "tutor", t: "A tutor: explain things step by step and ask me questions to check I understand" },
      { v: "practice", t: "A practice quiz: ask me questions, then score my answers out of 5 and give feedback" }
    ].forEach(function (m, i) {
      var id = "psb-mode-" + m.v;
      var input = el("input", { type: "radio", name: "psb-mode", id: id, value: m.v });
      if (i === 0) input.checked = true;
      input.addEventListener("change", function () { state.mode = m.v; update(); });
      modeWrap.appendChild(el("label", { class: "psb-option", for: id }, [input, el("span", { text: m.t })]));
    });
    modeGroup.appendChild(modeWrap);
    app.appendChild(modeGroup);

    // --- Topics ---
    var topicGroup = el("div", { class: "psb-field" }, [el("h3", { text: stepTitle("Which topic(s)?") })]);
    var topicWrap = el("div", { class: "psb-options", id: "psb-topics" });
    topicGroup.appendChild(topicWrap);
    app.appendChild(topicGroup);

    function renderTopics() {
      topicWrap.innerHTML = "";
      var course = courseById(state.courseId);

      var wyId = "psb-topic-wholeyear";
      var wyInput = el("input", { type: "checkbox", id: wyId });
      wyInput.checked = state.wholeYear;
      wyInput.addEventListener("change", function () {
        state.wholeYear = wyInput.checked;
        Array.prototype.forEach.call(topicWrap.querySelectorAll("input.psb-fa"), function (cb) {
          cb.disabled = wyInput.checked;
          if (wyInput.checked) cb.checked = false;
        });
        if (wyInput.checked) state.topics = [];
        update();
      });
      topicWrap.appendChild(el("label", { class: "psb-option", for: wyId }, [
        wyInput,
        el("span", { text: "Big review: every topic in " + course.courseLabel })
      ]));

      var lastBranch = null;
      course.focusAreas.forEach(function (a) {
        if (a.branch && a.branch !== lastBranch) {
          topicWrap.appendChild(el("p", { class: "psb-hint psb-subject", text: a.branch }));
          lastBranch = a.branch;
        }
        var id = "psb-topic-" + a.code.replace(/[^a-z0-9]+/gi, "-");
        var input = el("input", { type: "checkbox", id: id, value: a.code, class: "psb-fa" });
        input.disabled = state.wholeYear;
        input.checked = state.topics.indexOf(a.code) !== -1;
        input.addEventListener("change", function () {
          if (input.checked) {
            if (state.topics.indexOf(a.code) === -1) state.topics.push(a.code);
          } else {
            state.topics = state.topics.filter(function (t) { return t !== a.code; });
          }
          update();
        });
        topicWrap.appendChild(el("label", { class: "psb-option", for: id }, [
          input, el("span", { text: a.name })
        ]));
      });
    }
    renderTopics();

    // --- Confidence ---
    var confGroup = el("div", { class: "psb-field" }, [el("h3", { text: stepTitle("How confident do you feel about this right now?") })]);
    var confWrap = el("div", { class: "psb-options" });
    CONFIDENCE.forEach(function (c, i) {
      var id = "psb-conf-" + c.id;
      var input = el("input", { type: "radio", name: "psb-conf", id: id, value: c.id });
      if (i === 0) input.checked = true;
      input.addEventListener("change", function () { state.confidenceId = c.id; update(); });
      confWrap.appendChild(el("label", { class: "psb-option", for: id }, [input, el("span", { text: c.label })]));
    });
    confGroup.appendChild(confWrap);
    app.appendChild(confGroup);

    // --- Notes ---
    var notesGroup = el("div", { class: "psb-field" }, [
      el("h3", { text: stepTitle("Anything specific? (optional)") }),
      notesHint
    ]);
    var notes = el("textarea", {
      class: "psb-notes",
      rows: "2",
      placeholder: "Optional. Leave blank if nothing in particular. Please don't put personal information here.",
      "aria-label": "Anything specific (optional)"
    });
    notes.addEventListener("input", function () { state.notes = notes.value; update(); });
    notesGroup.appendChild(notes);
    app.appendChild(notesGroup);

    // --- Output ---
    var outGroup = el("div", { class: "psb-field" }, [el("h3", { text: "Your prompt" })]);
    var status = el("p", { class: "psb-status", id: "psb-status", role: "status", "aria-live": "polite" });
    var out = el("textarea", { class: "psb-output", id: "psb-output", rows: "16", readonly: "readonly", "aria-label": "Generated prompt" });
    var copyBtn = el("button", { type: "button", class: "psb-btn", id: "psb-copy" }, ["Copy to clipboard"]);
    var copyTimer = null;

    function copied(ok) {
      clearTimeout(copyTimer);
      if (ok) {
        copyBtn.textContent = "Copied ✓";
        status.textContent = "Copied! Now paste it into your AI tool as your first message.";
      } else {
        status.textContent = "Couldn't copy automatically. Click in the box, select all the text and copy it yourself.";
      }
      copyTimer = setTimeout(function () {
        copyBtn.textContent = "Copy to clipboard";
        update();
      }, 2500);
    }
    function fallbackCopy() {
      var ok = false;
      try {
        out.select();
        ok = document.execCommand("copy");
      } catch (e) { ok = false; }
      copied(ok);
    }
    copyBtn.addEventListener("click", function () {
      var text = out.value;
      if (!text) return;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { copied(true); }, fallbackCopy);
      } else {
        fallbackCopy();
      }
    });
    outGroup.appendChild(status);
    outGroup.appendChild(out);
    outGroup.appendChild(copyBtn);
    app.appendChild(outGroup);

    function update() {
      var text = buildPrompt(state);
      if (text) {
        out.value = text;
        copyBtn.disabled = false;
        status.textContent = "";
      } else {
        out.value = "";
        copyBtn.disabled = true;
        status.textContent = state.wholeYear
          ? ""
          : "Pick at least one topic (or “Big review”) to build your prompt.";
      }
    }

    update();
  }

  if (typeof document !== "undefined") {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", init);
    } else {
      init();
    }
  }

  if (typeof module !== "undefined") module.exports = { COURSES: COURSES, CONFIDENCE: CONFIDENCE, buildPrompt: buildPrompt };
})();
