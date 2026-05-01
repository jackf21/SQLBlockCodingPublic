# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'form.ui'
##
## Created by: Qt User Interface Compiler version 6.11.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QAction, QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QApplication, QHBoxLayout, QHeaderView, QMainWindow,
    QMenu, QMenuBar, QPlainTextEdit, QScrollArea,
    QSizePolicy, QTableView, QVBoxLayout, QWidget)

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1185, 758)
        MainWindow.setMinimumSize(QSize(1185, 758))
        self.action1 = QAction(MainWindow)
        self.action1.setObjectName(u"action1")
        self.actionSave = QAction(MainWindow)
        self.actionSave.setObjectName(u"actionSave")
        self.actionSave_as = QAction(MainWindow)
        self.actionSave_as.setObjectName(u"actionSave_as")
        self.actionEdit = QAction(MainWindow)
        self.actionEdit.setObjectName(u"actionEdit")
        self.actionAdd_Connection = QAction(MainWindow)
        self.actionAdd_Connection.setObjectName(u"actionAdd_Connection")
        self.centralWidget = QWidget(MainWindow)
        self.centralWidget.setObjectName(u"centralWidget")
        self.centralWidget.setEnabled(True)
        self.horizontalLayout = QHBoxLayout(self.centralWidget)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.blockStorageScrollArea = QScrollArea(self.centralWidget)
        self.blockStorageScrollArea.setObjectName(u"blockStorageScrollArea")
        self.blockStorageScrollArea.setStyleSheet(u"background-color: #f0f0f0; border: 1px solid #555;")
        self.blockStorageScrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.blockStorageScrollArea.setWidgetResizable(True)
        self.blockStorageContents = QWidget()
        self.blockStorageContents.setObjectName(u"blockStorageContents")
        self.blockStorageContents.setGeometry(QRect(0, 0, 191, 716))
        self.blockStorageContents.setStyleSheet(u"background-color: #f0f0f0; border: 1px solid #555;")
        self.blockStorageLayout = QVBoxLayout(self.blockStorageContents)
        self.blockStorageLayout.setObjectName(u"blockStorageLayout")
        self.blockStorageScrollArea.setWidget(self.blockStorageContents)

        self.horizontalLayout.addWidget(self.blockStorageScrollArea)

        self.codeAreaLayout = QVBoxLayout()
        self.codeAreaLayout.setObjectName(u"codeAreaLayout")
        self.codeAreaWidget = QWidget(self.centralWidget)
        self.codeAreaWidget.setObjectName(u"codeAreaWidget")
        self.codeAreaWidget.setStyleSheet(u"background-color: #f0f0f0; border: 1px solid #555;")

        self.codeAreaLayout.addWidget(self.codeAreaWidget)


        self.horizontalLayout.addLayout(self.codeAreaLayout)

        self.displayLayout = QVBoxLayout()
        self.displayLayout.setObjectName(u"displayLayout")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.resultsTable = QTableView(self.centralWidget)
        self.resultsTable.setObjectName(u"resultsTable")

        self.verticalLayout.addWidget(self.resultsTable)


        self.displayLayout.addLayout(self.verticalLayout)

        self.consoleOutput = QPlainTextEdit(self.centralWidget)
        self.consoleOutput.setObjectName(u"consoleOutput")
        self.consoleOutput.setReadOnly(True)

        self.displayLayout.addWidget(self.consoleOutput)


        self.horizontalLayout.addLayout(self.displayLayout)

        self.horizontalLayout.setStretch(0, 1)
        self.horizontalLayout.setStretch(1, 3)
        self.horizontalLayout.setStretch(2, 2)
        MainWindow.setCentralWidget(self.centralWidget)
        self.menuBar = QMenuBar(MainWindow)
        self.menuBar.setObjectName(u"menuBar")
        self.menuBar.setGeometry(QRect(0, 0, 1185, 22))
        self.menuMenu = QMenu(self.menuBar)
        self.menuMenu.setObjectName(u"menuMenu")
        MainWindow.setMenuBar(self.menuBar)

        self.menuBar.addAction(self.menuMenu.menuAction())
        self.menuMenu.addAction(self.actionAdd_Connection)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.action1.setText(QCoreApplication.translate("MainWindow", u"1", None))
        self.actionSave.setText(QCoreApplication.translate("MainWindow", u"Save", None))
        self.actionSave_as.setText(QCoreApplication.translate("MainWindow", u"Save as", None))
        self.actionEdit.setText(QCoreApplication.translate("MainWindow", u"Edit", None))
        self.actionAdd_Connection.setText(QCoreApplication.translate("MainWindow", u"Add Connection", None))
        self.menuMenu.setTitle(QCoreApplication.translate("MainWindow", u"Menu", None))
    # retranslateUi

