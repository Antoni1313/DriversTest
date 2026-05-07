from PyQt6 import QtCore, QtGui, QtWidgets
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtCore import QTimer, QUrl
from PyQt6.QtMultimedia import QSoundEffect
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
import numpy as np
import random
import time
import sys
import wave
import tempfile
import os

class Ui_MainWindow(object):
    def __init__(self):
        self.stages = [
            lambda: self.setupMainMenu("Drivers Test", "Press SPACE to start"),
            lambda: self.setupMainMenu("First Test", "You will need to press SPACE whenever the red screen becomes green. The first test is introductory."), 
            lambda: self.firstTest(isIntroductory=True),
            lambda: self.firstTest(isIntroductory=False),
            lambda: self.firstTest(isIntroductory=False),
            lambda: self.firstTest(isIntroductory=False),
            lambda: self.setupMainMenu("First test finished", f"Results: {self.getCurrentResults(1, 4)}\nPress SPACE to continue."),
            lambda: self.setupMainMenu("Second Test", "You will need to press SPACE whenever you hear the sound. The first test is introductory."), 
            lambda: self.secondTest(isIntroductory=True),
            lambda: self.secondTest(isIntroductory=False),
            lambda: self.secondTest(isIntroductory=False),
            lambda: self.secondTest(isIntroductory=False),
            lambda: self.setupMainMenu("Second test finished", f"Results: {self.getCurrentResults(4, 7)}\nPress SPACE to continue."),
            lambda: self.setupMainMenu("Third Test", "You will need to press SPACE whenever the screen becomes green. The first test is introductory."),
            lambda: self.thirdTest(isIntroductory=True),
            lambda: self.thirdTest(isIntroductory=False),
            lambda: self.thirdTest(isIntroductory=False),
            lambda: self.thirdTest(isIntroductory=False),
            lambda: self.setupMainMenu("Third test finished", f"Results: {self.getCurrentResults(7, 10)}\nPress SPACE to continue."),
            lambda: self.setupMainMenu("Fourth Test", "You will need to press SPACE whenever you hear high frequency sound. The first test is introductory."),
            lambda: self.fourthTest(isIntroductory=True),
            lambda: self.fourthTest(isIntroductory=False),
            lambda: self.fourthTest(isIntroductory=False),
            lambda: self.fourthTest(isIntroductory=False),
            lambda: self.setupMainMenu("Fourth test finished", f"Results: {self.getCurrentResults(10, 13)}\nPress SPACE to continue."),
            lambda: self.showFinalResults()
        ]

        self.stagesCount = 1
        self.testCount = 1
        self.startTime = 0.0

        self.currentTestIsIntro = False
        self.isInTest = False
        self.isInWaitingPhase = False
        self.clickedEarly = False

        self.pickedColor = None
        self.pickedSound = None
        self.actionTimer = QTimer()
        self.actionTimer.setSingleShot(True)
        
        self.results = {}
        self._translate = QtCore.QCoreApplication.translate

        self.setupAudio()

    def setupMainWindow(self, MainWindow):
        self.mainWindow = MainWindow
        self.mainWindow.keyPressEvent = self.keyPressEvent
        self.mainWindow.setObjectName("MainWindow")
        self.mainWindow.resize(800, 600)
        self.mainWindow.setFixedSize(800, 600)
        
        self.centralwidget = QtWidgets.QWidget(parent=self.mainWindow)
        self.centralwidget.setObjectName("centralwidget")
        
        self.mainLabel = QtWidgets.QLabel(parent=self.centralwidget)
        self.mainLabel.setGeometry(QtCore.QRect(200, 200, 400, 100))
        self.mainLabel.setLayoutDirection(QtCore.Qt.LayoutDirection.LeftToRight)
        self.mainLabel.setObjectName("mainLabel")
        self.mainLabel.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.mainLabel.setFont(QtGui.QFont("Arial", 20, QtGui.QFont.Weight.Bold))
        
        self.secondaryLabel = QtWidgets.QLabel(parent=self.centralwidget)
        self.secondaryLabel.setGeometry(QtCore.QRect(100, 300, 600, 100))
        self.secondaryLabel.setLayoutDirection(QtCore.Qt.LayoutDirection.LeftToRight)
        self.secondaryLabel.setObjectName("secondaryLabel")
        self.secondaryLabel.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.secondaryLabel.setWordWrap(True)
        self.secondaryLabel.setFont(QtGui.QFont("Arial", 14))
        
        self.mainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QtWidgets.QMenuBar(parent=self.mainWindow)
        self.menubar.setGeometry(QtCore.QRect(0, 0, 800, 22))
        self.menubar.setObjectName("menubar")
        self.mainWindow.setMenuBar(self.menubar)
        self.mainWindow.setWindowTitle(self._translate("MainWindow", "Drivers Test"))
        
        self.setupMainMenu("Drivers Test", "Press SPACE to start")
        QtCore.QMetaObject.connectSlotsByName(self.mainWindow)

    def setupAudio(self):
        low_beep_path = self.create_wav_file(400, 500, "low_beep.wav")
        high_beep_path = self.create_wav_file(1000, 500, "high_beep.wav")

        self.sound_low = QSoundEffect()
        self.sound_low.setSource(QUrl.fromLocalFile(low_beep_path))
        self.sound_low.setVolume(1.0)

        self.sound_high = QSoundEffect()
        self.sound_high.setSource(QUrl.fromLocalFile(high_beep_path))
        self.sound_high.setVolume(1.0)

    def create_wav_file(self, frequency, duration_ms, filename):
        sample_rate = 44100
        num_samples = int(sample_rate * (duration_ms / 1000))
        t = np.linspace(0, duration_ms / 1000, num_samples, False)
        wave_data = np.sin(frequency * t * 2 * np.pi)
        fade_duration_ms = 10
        fade_samples = int(sample_rate * (fade_duration_ms / 1000))
        envelope = np.ones(num_samples)
        envelope[:fade_samples] = np.linspace(0.0, 1.0, fade_samples)
        envelope[-fade_samples:] = np.linspace(1.0, 0.0, fade_samples)
        wave_data = wave_data * envelope
        audio = (wave_data * 32767).astype(np.int16).tobytes()
        filepath = os.path.join(tempfile.gettempdir(), filename)
        
        with wave.open(filepath, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(audio)
            
        return filepath

    def getCurrentResults(self, xRange, yRange):
        return [self.results[f"test{i}"] for i in range(xRange, yRange)]

    def resetTimer(self):
        self.actionTimer.stop()
        try:
            self.actionTimer.timeout.disconnect()
        except TypeError:
            pass

    def keyPressEvent(self, event):
        if isinstance(event, QKeyEvent):
            if event.key() == QtCore.Qt.Key.Key_Space:
                if not self.isInTest:
                    if self.stagesCount >= len(self.stages):
                        sys.exit()
                    self.stages[self.stagesCount]()
                    self.stagesCount += 1
                else:
                    if self.isInWaitingPhase:
                        self.clickedEarly = True
                        self.isInTest = False
                        self.resetTimer()
                        self.stagesCount -= 1
                        self.setupMainMenu("Too soon!", " ")
                    else:
                        reaction_time = time.perf_counter() - self.startTime
                        ms_time = int(reaction_time * 1000)
                        self.isInTest = False
                        self.resetTimer()
                        if not self.currentTestIsIntro:
                            self.results[f"test{self.testCount}"] = ms_time
                            self.testCount += 1
                        self.setupMainMenu(f"Time: {ms_time} ms", "Press SPACE to continue.")

    def setupMainMenu(self, mainText, secondaryText, color="#000000"):
        self.mainWindow.setStyleSheet(f"background-color: {color};")
        self.mainLabel.setText(self._translate("MainWindow", mainText))
        self.secondaryLabel.setText(self._translate("MainWindow", secondaryText))
    
    def firstTest(self, isIntroductory):
        self.currentTestIsIntro = isIntroductory
        self.isInTest = True
        self.isInWaitingPhase = True
        self.clickedEarly = False
        
        self.setupMainMenu(" ", " ", color="#FF0000")
        testTime = random.randint(2000, 5000)
        self.actionTimer.timeout.connect(self.turnScreenGreen)
        self.actionTimer.start(testTime)

    def turnScreenGreen(self):
        if self.clickedEarly:
            return 
        self.mainWindow.setStyleSheet("background-color: green;")
        self.isInWaitingPhase = False
        self.startTime = time.perf_counter()

    def secondTest(self, isIntroductory):
        self.currentTestIsIntro = isIntroductory
        self.isInTest = True
        self.isInWaitingPhase = True
        self.clickedEarly = False
        self.setupMainMenu(" ", " ", color="#000000")
        testTime = random.randint(2000, 5000)
        self.actionTimer.timeout.connect(self.turnSoundOn)
        self.actionTimer.start(testTime)

    def turnSoundOn(self):
        if self.clickedEarly:
            return 
        self.isInWaitingPhase = False
        self.sound_high.play()
        self.startTime = time.perf_counter()

    def thirdTest(self, isIntroductory):
        self.setupMainMenu(" ", " ", color="#000000")
        self.resetTimer()
        self.currentTestIsIntro = isIntroductory
        self.isInTest = True
        self.isInWaitingPhase = True
        self.clickedEarly = False
        randomNumber = random.randint(0, 1)
        self.pickedColor = ["#FF0000", "#00FF00"][randomNumber]
        testTime = random.randint(2000, 5000)
        self.actionTimer.timeout.connect(self.turnScreenForThirdTest)
        self.actionTimer.start(testTime)

    def turnScreenForThirdTest(self):
        if self.clickedEarly:
            return 
        self.resetTimer()
        self.setupMainMenu(" ", " ", color=self.pickedColor)
        if self.pickedColor == "#FF0000":
            self.pickedColor = None
            self.actionTimer.timeout.connect(self.restartThirdTest)
            self.actionTimer.start(1000)
        else:
            self.pickedColor = None
            self.isInWaitingPhase = False
            self.startTime = time.perf_counter()

    def restartThirdTest(self):
        self.resetTimer()
        self.thirdTest(isIntroductory=self.currentTestIsIntro)

    def fourthTest(self, isIntroductory):
        self.setupMainMenu(" ", " ", color="#000000")
        self.resetTimer()
        self.currentTestIsIntro = isIntroductory
        self.isInTest = True
        self.isInWaitingPhase = True
        self.clickedEarly = False
        randomNumber = random.randint(0, 1)
        self.pickedSound = ["LOW", "HIGH"][randomNumber] 
        testTime = random.randint(2000, 5000)
        self.actionTimer.timeout.connect(self.turnSoundOnForFourthTest)
        self.actionTimer.start(testTime)

    def turnSoundOnForFourthTest(self):
        if self.clickedEarly:
            return
        self.resetTimer()
        if self.pickedSound == "LOW":
            self.sound_low.play()
            self.pickedSound = None
            self.actionTimer.timeout.connect(self.restartFourthTest)
            self.actionTimer.start(1000)
        else:
            self.sound_high.play()
            self.pickedSound = None
            self.isInWaitingPhase = False
            self.startTime = time.perf_counter()

    def restartFourthTest(self):
        self.resetTimer()
        self.fourthTest(isIntroductory=self.currentTestIsIntro)

    def showFinalResults(self):
        self.isInTest = True
        self.mainWindow.setStyleSheet("background-color: #f0f0f0;")
        self.mainLabel.hide()
        self.secondaryLabel.hide()

        sv_times = self.getCurrentResults(1, 4)
        sa_times = self.getCurrentResults(4, 7)
        cv_times = self.getCurrentResults(7, 10)
        ca_times = self.getCurrentResults(10, 13)
        avg_sv = sum(sv_times) / len(sv_times)
        avg_sa = sum(sa_times) / len(sa_times)
        avg_cv = sum(cv_times) / len(cv_times)
        avg_ca = sum(ca_times) / len(ca_times)

        NORM_SV = 300
        NORM_SA = 250
        NORM_CV = 400
        NORM_CA = 350

        results = []
        if avg_sv < NORM_SV:
            results.append("Simple vision: \nNormal")
        else:
            results.append("Simple vision: \nBeyond the norm")

        if avg_sa < NORM_SA:
            results.append("Simple listening: \nNormal")
        else:
            results.append("Simple listening: \nBeyond the norm")

        if avg_cv < NORM_CV:
            results.append("Complex vision: \nNormal")
        else:
            results.append("Complex vision: \nBeyond the norm")

        if avg_ca < NORM_CA:
            results.append("Complex listening: \nNormal")
        else:
            results.append("Complex listening: \nBeyond the norm")

        if avg_sv >= avg_cv or avg_sa >= avg_ca:
            results.append("\nAnomaly: simple time is lesser \nthan complex.")
        else:
            results.append("\nNormal: simple time is greater \nthan complex.")

        text = (
            "DRIVER TEST RESULTS\n"
            "-----------------------------------\n"
            f"1. Simple vision: {avg_sv:.1f} ms\n(Normal < {NORM_SV} ms)\n"
            f"2. Simple listening: {avg_sa:.1f} ms\n(Normal < {NORM_SA} ms)\n"
            f"3. Complex vision: {avg_cv:.1f} ms\n(Normal < {NORM_CV} ms)\n"
            f"4. Complex listening: {avg_ca:.1f} ms\n(Normal < {NORM_CA} ms)\n"
            "-----------------------------------\n"
            + "\n".join(results) 
            + "\n\nPress SPACE, to exit"
        )

        fig, (ax_text, ax_chart) = plt.subplots(1, 2, figsize=(10, 5), gridspec_kw={'width_ratios': [1, 1.5]})
        fig.patch.set_facecolor('#f0f0f0')
        ax_text.axis('off')
        ax_text.text(0.0, 0.5, text, fontsize=11, verticalalignment='center')

        categories = ['Simple\nvision', 'Simple\nlistening', 'Complex\nvision', 'Complex\nlistening']
        avgs = [avg_sv, avg_sa, avg_cv, avg_ca]
        kolory = ["#FF0000", '#00FF00', '#FFFF00', '#0000FF']
        bars = ax_chart.bar(categories, avgs, color=kolory)
        ax_chart.set_ylabel('Avarage time [ms]')
        ax_chart.set_ylim(0, max(avgs) + 150)
        ax_chart.grid(axis='y', linestyle='--', alpha=0.7)
        for bar in bars:
            yval = bar.get_height()
            ax_chart.text(bar.get_x() + bar.get_width()/2, yval + 10, int(yval), ha='center', va='bottom', fontweight='bold')
        plt.tight_layout()

        self.canvas = FigureCanvas(fig)
        self.layout = QtWidgets.QVBoxLayout(self.centralwidget)
        self.layout.addWidget(self.canvas)
        self.isInTest = False


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    MainWindow = QtWidgets.QMainWindow()
    ui = Ui_MainWindow()
    ui.setupMainWindow(MainWindow)
    MainWindow.show()
    sys.exit(app.exec())