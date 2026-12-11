# Music Note Analysis
                   # Exploring the Connection Between Musical Patterns and Human Emotions

Can the movement of musical notes tell us something about how music makes us feel?

That's the question behind this project.

Music is more than just sound. It is a combination of notes, frequencies, rhythm, and transitions. These elements create different musical experiences.

Through this project, I aim to understand these patterns using Digital Signal Processing (DSP) and explore their possible connection with human emotions and Music Therapy.

                  # The Idea Behind the Project
Have you ever noticed how some music feels calming, while other music makes you feel energetic or excited?

One thing I want to explore is whether these experiences have any relationship with the way musical notes behave.

For example:

Do longer, stable notes have any association with calmness?

Can frequent pitch changes be associated with excitement or energy?

Do ascending and descending note patterns contribute to different musical experiences?

Can recurring note transitions reveal meaningful musical patterns?

The goal is to investigate these questions through data rather than assumptions.

Ultimately, I hope this analysis can contribute towards building a logical, research-based approach to understanding music used in Music Therapy.

                             # What Does the Project Do?

The current implementation takes an audio recording and breaks its musical structure into measurable patterns.

Here's what it can do:

1. Audio Analysis

Loads an audio file.

Extracts its sampling rate and duration.

Preserves the original sampling rate.

2. Pitch Detection

Uses the pYIN algorithm to detect fundamental frequencies.

Identifies voiced frames.

Converts detected frequencies into MIDI note numbers.

Applies median filtering to reduce small pitch fluctuations.

3. Note Event Detection

Identifies individual musical note events.

Records the start time and end time of each note.

Calculates the duration of every detected note.

Filters out very short note events.

4. Note Duration Analysis

Calculates the average duration of each musical note.

Finds the overall average note duration.

Counts how frequently each note occurs.

5. Pitch Movement Analysis

Studies how one note moves to the next.

It identifies:

Ascending transitions.

Descending transitions.

Constant pitch transitions.

Significant pitch jumps.

It also calculates the rate of pitch change in semitones per second.

6. Pitch Transition Analysis

This is one of the most interesting parts of the project!

The project builds a 12 × 12 Pitch Transition Matrix to study how frequently one musical note is followed by another.

It calculates:

Transition counts.

Transition probabilities.

Relationships between consecutive note categories.

Notes from different octaves are grouped together.

For example, C3, C4, and C5 are all treated as C.


                                  # Technologies Used

- Python
- Librosa – audio and music analysis
- NumPy – numerical computations
- Signal Processing – pitch and frequency analysis
- Scipy - Median filtering and pitch smoothing
- Matplotlib - Graphs and visualizations
- pYIN - Fundamental frequency estimation

                                      # HOW IT WORKS

The basic workflow of the project is:

Audio Recording  
      ↓  
Audio Loading  
      ↓  
Pitch Detection
    (pYIN)
      ↓  
Frequency Extraction  
      ↓  
Frequency to Musical Note  
      ↓  
Note Event Detection
      ↓  
Duration Analysis
      ↓  
Pitch Movement Analysis
      ↓
Transition Matrix
      ↓
Graphs & Visualization
      ↓
Project Summary


                                #Visualizing the Music
The project generates visual representations to make musical patterns easier to understand:-

A) Note Movement Graph: Shows how detected pitches change over time.

B) Rate of Change Graph: Shows how quickly the pitch moves between consecutive notes.

C) Transition Probability Heatmap: Displays the probability of moving from one note to another.

D) These visualizations help turn audio information into patterns that can be studied and compared.


                                    #Future Scope
This is where I want to take the project next.

The current version focuses on identifying and analyzing musical patterns. The next step is to explore their possible relationship with emotional responses.

Some directions I would love to investigate:

Emotion and Note Patterns: Studying whether certain pitch movements and note transitions are associated with particular emotional experiences.

Musical Stability: Exploring the relationship between note duration, repetition, and perceived calmness.

Pattern Comparison: Comparing musical pieces associated with different emotional experiences.

Music Therapy Research: Exploring how measurable musical characteristics could contribute to a better understanding of music used in therapeutic settings.

Data-Driven Insights: Building a foundation for studying musical patterns alongside human emotional responses.

The long-term vision is to move beyond simply identifying notes and start understanding what their patterns might mean.

This is an exploratory research direction, not a validated emotion-detection or music therapy system.


                             #A Little More About This Project
This project started with a simple question about musical notes.

But the more I explored, the more interesting the possibilities became.

I don't just want to know which notes are present in a song. I want to understand how they move, how they interact, and whether these patterns can help us study the way people experience music.

Because sometimes, understanding music starts with understanding its smallest building blocks: the notes. 🎶

Still learning, still experimenting, and hopefully, a lot more to explore!
                                    



The project currently uses the **pYIN pitch detection algorithm** provided by Librosa.
