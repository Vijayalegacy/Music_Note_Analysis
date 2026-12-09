import librosa
import numpy as np
from scipy.ndimage import median_filter
from collections import defaultdict

# Get uploaded file name
filename = "baby_laugh.mp3"
FRAME_LENGTH = 2048
HOP_LENGTH = 256

MIN_NOTE_DURATION = 0.08
MAX_GAP_FRAMES = 2
JUMP_THRESHOLD = 3  #SEMITONES

# 1. Load audio
audio, sr = librosa.load(filename, sr=None)
audio_duration = len(audio) / sr

print("Audio loaded successfully!")
print("Sampling rate:", sr, "Hz")
print("Duration:", round(audio_duration, 2), "seconds")

# 2. Detect pitch using PYIN
f0, voiced_flag, voiced_prob = librosa.pyin(
    audio,
    fmin=librosa.note_to_hz("C2"),
    fmax=librosa.note_to_hz("C7"),
    sr = sr,
    frame_length = FRAME_LENGTH,
    hop_length = HOP_LENGTH
)
times = librosa.frames_to_time(
    np.arange(len(f0)),
    sr=sr,
    hop_length=HOP_LENGTH
)
valid = voiced_flag & np.isfinite(f0)

# 3. Convert frequency into MIDI note numbers
midi_values = np.full(len(f0), np.nan)

midi_values[valid] = librosa.hz_to_midi(f0[valid])

# Smooth pitch estimates to reduce small fluctuations
if np.any(valid):

    indices = np.arange(len(midi_values))

    filled = np.interp(
        indices,
        indices[valid],
        midi_values[valid]
    )

    smoothed = median_filter(filled, size=5)

    midi_values[valid] = np.round(
        smoothed[valid]
    ).astype(int)
# 4. IDENTIFY INDIVIDUAL NOTE EVENTS
note_events = []

start = None
current_note = None
last_valid = None

frame_duration = HOP_LENGTH / sr


def save_event(start_frame, end_frame, note):

    event_start = times[start_frame]
    event_end = times[end_frame] + frame_duration

    event_duration = event_end - event_start

    if event_duration >= MIN_NOTE_DURATION:

        note_events.append({
            "note": int(note),
            "start": event_start,
            "end": event_end,
            "duration": event_duration
        })


for i in range(len(midi_values)):

    if not valid[i]:
        continue

    note = int(midi_values[i])

    if start is None:

        start = i
        current_note = note
        last_valid = i

    elif (
        note == current_note
        and i - last_valid <= MAX_GAP_FRAMES + 1
    ):

        last_valid = i

    else:

        save_event(start, last_valid, current_note)

        start = i
        current_note = note
        last_valid = i


# Save the final event
if start is not None:

    save_event(start, last_valid, current_note)
    
# 5. Display detected notes
print("\n---------------Detected note events---------------:\n")
if not note_events:

    print("No notes detected. Try a clearer audio recording.")

else:

    for i, event in enumerate(note_events, start=1):

        note_name = librosa.midi_to_note(event["note"])

        print(
            f"{i}. {note_name} | "
            f"Start: {event['start']:.2f}s | "
            f"End: {event['end']:.2f}s | "
            f"Duration: {event['duration']:.3f}s"
        )
# 6. AVERAGE DURATION OF EACH NOTE
note_durations = defaultdict(list)

for event in note_events:

    note_name = librosa.midi_to_note(event["note"])

    note_durations[note_name].append(event["duration"])


print("\n---------------AVERAGE DURATION OF EACH NOTE--------------")
for note, durations in sorted(
    note_durations.items(),
    key=lambda item: librosa.note_to_midi(item[0])
):

    average = np.mean(durations)

    print(
        f"{note}: {average:.3f} seconds "
        f"({len(durations)} occurrences)"
    )


# Overall average duration
if note_events:

    overall_average = np.mean([
        event["duration"] for event in note_events
    ])

    print(
        "\nOverall average note duration:",
        round(overall_average, 3),
        "seconds"
    )
# 7. RATE OF CHANGE OF NOTES
print("\n----------------RATE OF CHANGE OF NOTES---------------\n")
event_times = []
event_notes = []
rate_times = []
rates = []

ascending = 0
descending = 0
constant = 0
pitch_jumps = 0

for event in note_events:

    midpoint = (event["start"] + event["end"]) / 2

    event_times.append(midpoint)
    event_notes.append(event["note"])


for i in range(1, len(note_events)):

    previous = note_events[i - 1]
    current = note_events[i]

    pitch_change = current["note"] - previous["note"]

    previous_time = (
        previous["start"] + previous["end"]
    ) / 2

    current_time = (
        current["start"] + current["end"]
    ) / 2

    time_change = current_time - previous_time

    if time_change <= 0:
        continue

    rate = pitch_change / time_change

    rate_times.append(current_time)
    rates.append(rate)

    previous_name = librosa.midi_to_note(previous["note"])
    current_name = librosa.midi_to_note(current["note"])

    print(f"{previous_name} -> {current_name}")

    print(f"Pitch change: {pitch_change:+d} semitones")

    print(f"Rate of change: {rate:.2f} semitones/second")

    if pitch_change > 0:

        print("Movement: Ascending")
        ascending += 1

    elif pitch_change < 0:

        print("Movement: Descending")
        descending += 1

    else:

        print("Movement: Constant")
        constant += 1

    if abs(pitch_change) >= JUMP_THRESHOLD:

        print("Pitch jump detected!")
        pitch_jumps += 1

    print()
# 8. PITCH TRANSITION MATRIX
#    GROUPED BY NOTE NAME (WITHOUT OCTAVE)

print("\n---------------PITCH TRANSITION MATRIX---------------\n")

if len(note_events) >= 2:

    # Convert MIDI notes into pitch classes
    # Example: C3, C4, C5 all become C
    grouped_notes = []
    note_labels = [
        "C", "C#", "D", "D#", "E", "F",
        "F#", "G", "G#", "A", "A#", "B"
    ]

    for event in note_events:

        midi_note = event["note"]

        # Convert MIDI number into pitch class (0-11)
        pitch_class = midi_note % 12

        # Use our own fixed note labels
        note_name = note_labels[pitch_class]

        grouped_notes.append(note_name)


    # Twelve musical note categories
    note_labels = [
        "C", "C#", "D", "D#", "E", "F",
        "F#", "G", "G#", "A", "A#", "B"
    ]

    note_to_index = {
        note: i for i, note in enumerate(note_labels)
    }

    n = len(note_labels)
    # Initialise transition count matrix
    transition_matrix = np.zeros(
        (n, n),
        dtype=int
    )

    # Count transitions between consecutive note events
    for i in range(1, len(grouped_notes)):

        previous_note = grouped_notes[i - 1]
        current_note = grouped_notes[i]

        row = note_to_index[previous_note]
        col = note_to_index[current_note]

        transition_matrix[row, col] += 1
     # Calculate transition probabilities
    row_totals = transition_matrix.sum(axis=1)

    probability_matrix = np.divide(
        transition_matrix,
        row_totals[:, np.newaxis],
        out=np.zeros_like(
            transition_matrix,
            dtype=float
        ),
        where=row_totals[:, np.newaxis] != 0
    )

    # DISPLAY TRANSITION COUNTS

    print("\nTRANSITION COUNTS")
    print("Rows = Previous note")
    print("Columns = Next note\n")

    print("       ", end="")

    for label in note_labels:
        print(f"{label:>7}", end="")

    print()

    for i, label in enumerate(note_labels):

        print(f"{label:>7}", end="")

        for j in range(n):

            print(
                f"{transition_matrix[i, j]:>7}",
                end=""
            )

        print()
     # DISPLAY TRANSITION PROBABILITIES

    print("\nTRANSITION PROBABILITIES")
    print("Each row represents the probability of the next note.\n")

    print("       ", end="")

    for label in note_labels:
        print(f"{label:>7}", end="")

    print()

    for i, label in enumerate(note_labels):

        print(f"{label:>7}", end="")

        for j in range(n):

            print(
                f"{probability_matrix[i, j]:>7.2f}",
                end=""
            )

        print()

    # GRAPH 3: PITCH TRANSITION MATRIX

    plt.figure(figsize=(12, 9))

    plt.imshow(
        probability_matrix,
        cmap="viridis",
        aspect="auto",
        interpolation="nearest",
        vmin=0,
        vmax=1
    )

    plt.colorbar(
        label="Transition Probability"
    )

    plt.xticks(
        np.arange(n),
        note_labels
    )

    plt.yticks(
        np.arange(n),
        note_labels
    )

    plt.title("Pitch Transition Probability Matrix")
    plt.xlabel("Next Note")
    plt.ylabel("Previous Note")

    plt.tight_layout()
    plt.show()


else:

    print("Not enough note events to calculate transitions.")
# 9. PROJECT SUMMARY
print("\n---------------PROJECT SUMMARY---------------\n")

print("Total note events:", len(note_events))

print("Ascending transitions:", ascending)
print("Descending transitions:", descending)
print("Constant transitions:", constant)
print("Pitch jumps:", pitch_jumps)

if note_events:

    overall_average = np.mean([
        event["duration"] for event in note_events
    ])

    print(
        "Overall average note duration:",
        round(overall_average, 3),
        "seconds"
    )

if rates:

    average_rate = np.mean([
        abs(r) for r in rates
    ])

    maximum_rate = max(
        abs(r) for r in rates
    )

    print(
        "Average absolute rate of change:",
        round(average_rate, 2),
        "semitones/second"
    )

    print(
        "Maximum absolute rate of change:",
        round(maximum_rate, 2),
        "semitones/second"
    )


# 10. GRAPH 1: NOTE MOVEMENT
if note_events:

    plt.figure(figsize=(13, 6))

    plt.step(
        event_times,
        event_notes,
        where="mid",
        linewidth=2,
        label="Detected pitch"
    )

    plt.scatter(
        event_times,
        event_notes
    )

    for x, y in zip(event_times, event_notes):

        label = librosa.midi_to_note(y)

        plt.annotate(
            label,
            (x, y),
            textcoords="offset points",
            xytext=(0, 7),
            ha="center"
        )

    plt.title("Musical Note Movement Over Time")
    plt.xlabel("Time (seconds)")
    plt.ylabel("MIDI Note Number")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show() 
# 11. GRAPH 2: RATE OF CHANGE
if rates:
    plt.figure(figsize = (13,5))
    plt.axhline(y = 0 , linestyle = "--")
    plt.plot(rate_times,rates,marker = "o" , label = "Rate of pitch change")
    plt.title("Rate of Change of Musical Notes")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Rate(semitones/second)")
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()
print("I AM DONE YARR THE ANALYSIS IS COMPLETED FINALLY HOPEFULLY WILL WORK MORE IF I CONTINUE RESERCHING .....BOII BOII(special bye i use to do )")

    
    
