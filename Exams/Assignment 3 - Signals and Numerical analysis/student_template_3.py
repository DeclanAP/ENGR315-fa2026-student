"""
CULMINATING ASSIGNMENT 3: Musical Note Detection

Create a program which detects the note being played from the given audio file based on its frequency.
It is up to you to employ an appropriate methodology to process the audio signal and detect the note.
The relevant data file is named "Guitar-note-1.wav" and is located in data > musical-notes.
In the same directory, we also provide a reference for the corresponding frequencies of each note.

Your code needs to be successful as well as sufficiently commented/documented to receive full credit.
We have provided a possible method for converting the .wav file to usable data below.
All file paths need to be relative and execute from this file's directory;
the Visual Studio Code setting "Python > Terminal: Execute in File Dir" 
must be enabled in File > Preferences > Settings.

See Canvas for additional requirements.
"""
import math
import matplotlib.pyplot as plt
from scipy.io import wavfile
import numpy as np
from scipy.signal import butter, filtfilt
from scipy import signal
from numpy.fft import fft
from scipy.fft import rfft, rfftfreq
import pandas as pd

def plotting_audio(fs, data):
    """
    TASK 1: Plotting a .WAV file given its sampling frequency and the dataset

    Inputs:
        fs: Sampling Frequency (Hz)
        data: Data set from the note file
    """
    time = np.arange(len(data)) / fs  #Creating X Axis for a time equal to number of data points to graph
    plt.figure(figsize=(10, 4))
    plt.plot(time, data, lw=0.6, label="Audio signal")
    plt.xlabel("Time (s)")
    plt.ylabel("Amplitude")
    plt.title(f"Task 1: Full audio signal for Guitar-note-1")
    plt.legend(loc="upper right")
    plt.grid(True)
    plt.show()

def signal_processing(fs, data):
    """
    Task 2: Signal Processing.  Graphing a processed Signal versus the orignal.

    Inputs:
        fs: Sampling Frequency (Hz)
        data: Data set from the note file
    
    Outputs:
        f0: Fundamental Frequency of the note
    
    """
    data = signal.detrend(data, type='constant')       #Detrending the data
    scale = np.max(np.abs(data))   # Scaling it down to -1 and 1
    data = data / scale    #Same as above
    sos = signal.butter(4, [5, 4500], btype='band', fs=fs, output='sos')  #Create first Bandpass Filter for extraneous values
    filtered = signal.sosfiltfilt(sos, data)  #Applying the Bandpass filter

    spectrum = np.abs(rfft(filtered))  #creting the fouriter trasnformation and making all the peaks positive to detect
    freqs = rfftfreq(len(filtered), 1/fs)  #Creating the range of frequencies given the length of the filtered data
    f0 = freqs[np.argmax(spectrum)]  #Finding the fundamental Frequency from the Fourier trasnformation given the set of peaks of the frequencies
                                    #This takes the highest peak or the most common frequency

    sos = signal.butter(4, [0.8*f0, 1.2*f0], btype='band', fs=fs, output='sos')  #Second Bandpass Filter for the graph around the fundamental frequency.
    fundamental = signal.sosfiltfilt(sos, data)  #Applies the second Filtter


    # Graphing Functions below.  Descaling the data to graph and creating a time interval of 5 periods width to view the repeating pattern of the frequency
    data     = data * scale
    fundamental = fundamental * scale

    start = int(0.2 * fs)
    n = int(5 * fs / f0)  
    t = np.arange(len(data)) / fs
    plt.plot(t[start:start+n], data[start:start+n], label="Original")
    plt.plot(t[start:start+n], fundamental[start:start+n], label="Filtered")
    plt.xlabel("Time (s)") 
    plt.ylabel("Amplitude")
    plt.title("Original vs. Filtered Signal")
    plt.legend()
    plt.show()

    return f0

def match_note(f0):
    """
    Task 3: Signal Detection.  Comparing the frequency of a given Note to the reference.

    Inputs:
        f0: Fundamental Frequency of the note

    Outputs:
        note: The note corresponding to the detected frequency
        frequency: The frequency of the note which was detected
    
    """
    ref = pd.read_csv("../../data/musical-notes/note-frequencies-reference.csv", skiprows=1)
    freqs = ref["Hz"].to_numpy(dtype=float)
    notes = ref["Name"].values

    tol = 0.01          #Tolerance to compare the current frequency too
    step = 0.10         #Step amount to increase or decrease each cycle until complete

    i = np.argmin(np.abs(freqs - f0))

    if abs(f0 - freqs[i]) / freqs[i] <= tol:
        return notes[i], freqs[i]

    # otherwise add or subtract from f0 until it's within 1% of the reference
    if freqs[i] > f0:
        direction = 1  
    else:
        direction = -1
    adjusted = f0
    while abs(adjusted - freqs[i]) / freqs[i] > tol:
        adjusted += direction * step
    return notes[i], freqs[i]


if __name__ == "__main__":
    directorypath = "../../data/musical-notes/"  #Direscctory path up 2 from the data folder
    filename = "Guitar-note-1"     #File name
    filepath = directorypath + filename + ".wav"  #Adding all the 3 parts together to form the filepath
    fs, data = wavfile.read(filepath)

    plotting_audio(fs, data)
    f0 = signal_processing(fs, data)
    note, ref_f = match_note(f0)
    print(f"Detected {f0:.2f} Hz -> {note} ({ref_f} Hz)")

