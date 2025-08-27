from PySide6.QtCore import Qt, QThread, Signal, QSize
from PySide6.QtGui import QAction, QIcon, QPalette, QColor
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QSplitter,
    QToolBar, QLabel, QTableWidget, QTableWidgetItem, QAbstractItemView,
    QHeaderView, QPushButton, QLineEdit, QCheckBox, QGroupBox, QFormLayout,
    QComboBox, QSpinBox, QRadioButton, QFrame, QSizePolicy , QTextEdit
)
import sys
import psutil
import win32
import ctypes
import os

from ctypes import wintypes
# ثابت‌های WinAPI
PROCESS_QUERY_INFORMATION = 0x0400
PROCESS_VM_READ = 0x0010

def run_as_admin():
    if ctypes.windll.shell32.IsUserAnAdmin():
        return True
    else:
        # دوباره همین اسکریپت رو با دسترسی ادمین اجرا میکنه
        params = " ".join([f'"{arg}"' for arg in sys.argv])
        try:
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable, params, None, 1
            )
        except Exception as e:
            print("❌ Failed to elevate:", e)
        return False

if __name__ == "__main__":
    choice = input("Run with admin rights? (y/n): ").strip().lower()
    if choice == "y":
        if not run_as_admin():
            sys.exit(0)  # اگه ارتقا داد، همین نسخه رو ببند
    print("🚀 Running normally (no admin)...")
    
# ساختار MEMORY_BASIC_INFORMATION
class MEMORY_BASIC_INFORMATION(ctypes.Structure):
    _fields_ = [
        ("BaseAddress", wintypes.LPVOID),
        ("AllocationBase", wintypes.LPVOID),
        ("AllocationProtect", wintypes.DWORD),
        ("RegionSize", ctypes.c_size_t),
        ("State", wintypes.DWORD),
        ("Protect", wintypes.DWORD),
        ("Type", wintypes.DWORD),
    ]

kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)


class CEStyle:
    @staticmethod
    def apply(app):
        app.setStyle("Fusion")
        p = QPalette()
        p.setColor(QPalette.Window, QColor(23, 23, 23))
        p.setColor(QPalette.WindowText, QColor(230, 230, 230))
        p.setColor(QPalette.Base, QColor(14, 14, 14))
        p.setColor(QPalette.AlternateBase, QColor(28, 28, 28))
        p.setColor(QPalette.ToolTipBase, QColor(36, 36, 36))
        p.setColor(QPalette.ToolTipText, QColor(230, 230, 230))
        p.setColor(QPalette.Text, QColor(235, 235, 235))
        p.setColor(QPalette.Button, QColor(30, 30, 30))
        p.setColor(QPalette.ButtonText, QColor(235, 235, 235))
        p.setColor(QPalette.BrightText, QColor(255, 0, 0))
        p.setColor(QPalette.Highlight, QColor(79, 140, 255))
        p.setColor(QPalette.HighlightedText, QColor(0, 0, 0))
        app.setPalette(p)
        app.setStyleSheet("""
        QMainWindow, QWidget { font-family: 'Inter','Segoe UI',sans-serif; }
        QToolBar { background:#1f1f1f; border:0; padding:4px; }
        QLabel[role="banner"] { color:#cfcfcf; font-weight:600; }
        QTableWidget { gridline-color:#3a3a3a; selection-background-color:#4f8cff; selection-color:#000; }
        QHeaderView::section { background:#242424; color:#d8d8d8; padding:6px; border:0; border-bottom:1px solid #333; }
        QLineEdit, QComboBox, QSpinBox { background:#151515; border:1px solid #3a3a3a; border-radius:6px; padding:6px; }
        QGroupBox { border:1px solid #343434; border-radius:10px; margin-top:12px; padding:10px; }
        QGroupBox::title { subcontrol-origin: margin; left:12px; padding:0 6px; background:#1b1b1b; }
        QPushButton { background:#262626; border:1px solid #3a3a3a; border-radius:10px; padding:8px 12px; }
        QPushButton:hover { background:#2e2e2e; }
        QPushButton:pressed { background:#3a3a3a; }
        QCheckBox, QRadioButton { padding:4px; }
        QFrame#line { background:#303030; }
        """)
        
class Toolbar(QToolBar):
    def __init__(self):
        super().__init__()
        self.setIconSize(QSize(18, 18))
        self.setMovable(False)
        h1 = QHBoxLayout()

        # New
        act_new = QAction(QIcon.fromTheme("document-new"), "New", self)
        act_new.triggered.connect(self.show_processes)
        self.addAction(act_new)

        # Open
        act_open = QAction(QIcon.fromTheme("document-open"), "Open", self)
        self.addAction(act_open)

        # Save
        act_save = QAction(QIcon.fromTheme("document-save"), "Save", self)
        self.addAction(act_save)

        self.addSeparator()
        self.banner = QLabel("No Process Selected")
        self.banner.setProperty("role", "banner")
        self.addWidget(self.banner)
        self.addSeparator()
        self.addWidget(self.spacer())


    def spacer(self):
        s = QWidget()
        s.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        return s


    def action_icon(self, name):
        a = QAction(self)
        a.setIcon(QIcon.fromTheme(name))
        return a
    
    
    
    def show_processes(self):
        self.proc_window = ProcessWindow(self.parent())
        self.proc_window.show()
        
        
class RightPanel(QWidget):
    def __init__(self):
        super().__init__()
        root = QVBoxLayout(self)
        h1 = QHBoxLayout()
        self.btn_first = QPushButton("First Scan")
        self.btn_next = QPushButton("Next Scan")
        self.btn_undo = QPushButton("Undo Scan")
        self.value = QLineEdit()
        self.value.setPlaceholderText("Value")
        self.hex = QCheckBox("Hex")
        h_top = QHBoxLayout()
        h_top.addWidget(QLabel("Value:"))
        h_top.addWidget(self.value, 1)
        h_top.addWidget(self.hex)
        root.addLayout(h_top)
        h1.addWidget(self.btn_first)
        h1.addWidget(self.btn_next)
        h1.addWidget(self.btn_undo)
        root.addLayout(h1)

        g_basic = QGroupBox("Scan Mode")
        f = QFormLayout(g_basic)
        self.cb_scan_type = QComboBox(); self.cb_scan_type.addItems(["Exact Value","Increased Value","Decreased Value","Unknown Initial Value","Changed","Unchanged"])
        self.cb_value_type = QComboBox(); self.cb_value_type.addItems(["1 Byte","2 Bytes","4 Bytes","8 Bytes","Float","Double","Array of Byte","String"])
        self.cb_lua = QCheckBox("Lua formula")
        self.cb_not = QCheckBox("Not")
        w_mode = QWidget(); w_mode_l = QHBoxLayout(w_mode); w_mode_l.setContentsMargins(0,0,0,0)
        w_mode_l.addWidget(self.cb_lua); w_mode_l.addWidget(self.cb_not); w_mode_l.addStretch(1)
        f.addRow("Scan Type", self.cb_scan_type)
        f.addRow("Value Type", self.cb_value_type)
        f.addRow("", w_mode)
        root.addWidget(g_basic)

        g_mem = QGroupBox("Memory Scan Options")
        v = QVBoxLayout(g_mem)
        row1 = QHBoxLayout()
        self.cb_rng_all = QComboBox(); self.cb_rng_all.addItems(["All","Custom"])
        row1.addWidget(self.cb_rng_all, 1)
        v.addLayout(row1)

        addr = QGridForm()
        self.start = QLineEdit("0000000000000000")
        self.stop = QLineEdit("00007FFFFFFFFFFF")
        addr.add_row("Start", self.start)
        addr.add_row("Stop", self.stop)
        v.addLayout(addr)

        flags = QWidget(); flags_l = QGridLike(flags)
        self.chk_writable = QCheckBox("Writable")
        self.chk_copyonwrite = QCheckBox("CopyOnWrite")
        self.chk_active = QCheckBox("Active memory only")
        self.chk_executable = QCheckBox("Executable")
        self.chk_fastscan = QCheckBox("Fast Scan")
        self.spin_fastalign = QSpinBox(); self.spin_fastalign.setRange(1, 16); self.spin_fastalign.setValue(4)
        self.rb_align = QRadioButton("Alignment")
        self.rb_lastdigits = QRadioButton("Last Digits")
        self.rb_align.setChecked(True)

        flags_l.add(self.chk_writable, 0, 0)
        flags_l.add(self.chk_copyonwrite, 1, 0)
        flags_l.add(self.chk_active, 2, 0)
        flags_l.add(self.chk_executable, 0, 1)
        flags_l.add(self.chk_fastscan, 1, 1)
        flags_l.add(self.spin_fastalign, 1, 2)
        flags_l.add(self.rb_align, 2, 1)
        flags_l.add(self.rb_lastdigits, 2, 2)

        v.addWidget(flags)
        root.addWidget(g_mem)
        root.addStretch(1)
class GTable(QTableWidget):
    def __init__(self, columns):
        super().__init__(0, len(columns))
        self.setHorizontalHeaderLabels(columns)
        self.verticalHeader().setVisible(False)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setAlternatingRowColors(True)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)

    def add_placeholder_row(self, values):
        r = self.rowCount()
        self.insertRow(r)
        for c, v in enumerate(values):
            self.setItem(r, c, QTableWidgetItem(v))

class HSeparator(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("line")
        self.setFrameShape(QFrame.HLine)
        self.setFrameShadow(QFrame.Plain)
        self.setFixedHeight(2)

class QGridForm(QVBoxLayout):
    def add_row(self, label, widget):
        row = QHBoxLayout()
        row.addWidget(QLabel(label))
        row.addWidget(widget, 1)
        self.addLayout(row)

class QGridLike(QGridForm):
    def __init__(self, parent=None):
        super().__init__()
        self.container = QWidget(parent)
        self.layout = QHBoxLayout(self.container)

    def add(self, w, r, c):
        if not hasattr(self, "grid"):
            from PySide6.QtWidgets import QGridLayout
            self.grid = QGridLayout()
            self.grid.setContentsMargins(0,0,0,0)
            self.grid.setHorizontalSpacing(10)
            self.grid.setVerticalSpacing(6)
            self.layout.addLayout(self.grid)
        self.grid.addWidget(w, r, c)     
        
class Main(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Memory Scanner — Python")
        self.resize(1500, 800)
        self.toolbar = Toolbar()
        self.addToolBar(Qt.TopToolBarArea, self.toolbar)
        self.new_window = None

        central = QWidget()
        root = QVBoxLayout(central)

        top_bottom = QSplitter(Qt.Vertical)
        root.addWidget(top_bottom)

        top = QSplitter(Qt.Horizontal)
        top_bottom.addWidget(top)

        self.table_top = GTable(["Address", "Value", "Previous"])
        top.addWidget(self.table_top)

        self.right = RightPanel()
        self.right.setMinimumWidth(320)
        top.addWidget(self.right)

        mid_bar = QWidget()
        mid_layout = QHBoxLayout(mid_bar); mid_layout.setContentsMargins(8,0,8,0)
        icon = QLabel("🛇")
        icon.setFixedWidth(24)
        mid_layout.addWidget(HSeparator(), 1)
        mid_layout.addWidget(icon)
        mid_layout.addWidget(HSeparator(), 1)

        mid_container = QWidget()
        mid_v = QVBoxLayout(mid_container); mid_v.setContentsMargins(0,0,0,0)
        mid_v.addWidget(mid_bar)

        bottom_wrap = QWidget()
        bottom_v = QVBoxLayout(bottom_wrap); bottom_v.setContentsMargins(0,0,0,0)

        bottom_controls = QHBoxLayout()
        self.btn_memview = QPushButton("Memory View")
        bottom_controls.addWidget(self.btn_memview)
        bottom_controls.addStretch(1)
        self.btn_add_manual = QPushButton("Add Address Manually")
        bottom_controls.addWidget(self.btn_add_manual)

        self.table_bottom = GTable(["Active", "Description", "Address", "Type", "Value"])

        bottom_v.addLayout(bottom_controls)
        bottom_v.addWidget(self.table_bottom, 1)

        bottom_container = QWidget()
        bottom_container_layout = QVBoxLayout(bottom_container); bottom_container_layout.setContentsMargins(0,0,0,0)
        bottom_container_layout.addWidget(bottom_wrap)

        top_bottom.addWidget(bottom_container)
        top.setStretchFactor(0, 4)
        top.setStretchFactor(1, 1)
        top_bottom.setStretchFactor(0, 3)
        top_bottom.setStretchFactor(1, 2)

        self.setCentralWidget(central)

    def load_process_memory(self, pid: int):
        process = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
        if not process:
            return

        addr = 0
        mbi = MEMORY_BASIC_INFORMATION()

        while addr < 0x7FFFFFFFFFFF:  # یا 0xFFFFFFFF برای 32-bit
            base_addr_int = mbi.BaseAddress
            if base_addr_int is None:
                addr += 0x1000  # پیشروی به اندازه یک صفحه حافظه
                continue

            if not isinstance(base_addr_int, int):
                base_addr_int = ctypes.cast(base_addr_int, ctypes.c_void_p).value

            addr += mbi.RegionSize if mbi.RegionSize > 0 else 0x1000


        kernel32.CloseHandle(process)

###########processWindow
class ProcessWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Running Processes")
        self.resize(600, 400)
        layout = QVBoxLayout(self)

        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["PID", "Name"])
        self.table.cellDoubleClicked.connect(self.show_memory)
        layout.addWidget(self.table)

        for p in psutil.process_iter(['pid', 'name']):
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(p.info['pid'])))
            self.table.setItem(row, 1, QTableWidgetItem(str(p.info['name'])))
            
        # دکمه بستن بالای جدول
        close_button = QPushButton("✖ Close")
        close_button.clicked.connect(self.close)  # وقتی کلیک شد، پنجره بسته شود
        layout.addWidget(close_button)
        
    def show_memory(self, row, column):
        pid = int(self.table.item(row, 0).text())
        self.parent().load_process_memory(pid)
        self.close()

# Worker برای خواندن حافظه در ترد جداگانه
class MemoryWorker(QThread):
    result = Signal(list)

    def __init__(self, pid):
        super().__init__()
        self.pid = pid

    def enum_memory(self, pid):
        process = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ, False, pid)
        if not process:
            return

        self.table.setRowCount(0)
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Base Address", "Region Size", "Protect"])

        addr = 0
        mbi = MEMORY_BASIC_INFORMATION()

        protect_dict = {
            0x01: "NOACCESS", 0x02: "READONLY", 0x04: "READWRITE",
            0x10: "EXECUTE", 0x20: "EXECUTE_READ", 0x40: "EXECUTE_READWRITE"
        }

        while kernel32.VirtualQueryEx(process, ctypes.c_void_p(addr), ctypes.byref(mbi), ctypes.sizeof(mbi)):
            # فقط حافظه COMMIT رو نشون بده
            if mbi.State == 0x1000:  
                row = self.table.rowCount()
                self.table.insertRow(row)

                self.table.setItem(row, 0, QTableWidgetItem(hex(mbi.BaseAddress)))
                self.table.setItem(row, 1, QTableWidgetItem(str(mbi.RegionSize)))
                self.table.setItem(row, 2, QTableWidgetItem(protect_dict.get(mbi.Protect, hex(mbi.Protect))))

            if mbi.RegionSize == 0:
                break
            addr += mbi.RegionSize

        kernel32.CloseHandle(process)

        
class MemoryPanel(QWidget):
    def __init__(self, pid):
        super().__init__()
        self.setWindowTitle(f"Memory Regions of PID {pid}")
        self.resize(800, 400)
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.WindowCloseButtonHint)

        layout = QVBoxLayout(self)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Base Address", "Region Size", "State", "Protect", "Type"])
        layout.addWidget(self.table)

        # شروع خواندن حافظه با Worker
        self.worker = MemoryWorker(pid)
        self.worker.result.connect(self.update_table)
        self.worker.start()

    def update_table(self, rows):
        self.table.setRowCount(0)
        for row_data in rows:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, value in enumerate(row_data):
                self.table.setItem(row, col, QTableWidgetItem(value))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    CEStyle.apply(app)
    w = Main()
    w.show()
    sys.exit(app.exec())
