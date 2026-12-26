// AdwaiQta widget gallery.
//   adwaiqta-gallery                 -> interactive window
//   adwaiqta-gallery --shot out.png  -> render the gallery (and a menu) to PNG files
// Run with -style kvantum (or QT_STYLE_OVERRIDE=kvantum) to see the theme.
#include <QtWidgets>

static QWidget *buildGallery()
{
    auto *win = new QMainWindow;
    win->setWindowTitle("AdwaiQta Gallery");

    auto *mb = win->menuBar();
    auto *file = mb->addMenu("&File");
    file->addAction(QIcon::fromTheme("document-new"), "New Window");
    file->addAction("Open…");
    auto *chk = file->addAction("Show Hidden Files");
    chk->setCheckable(true);
    chk->setChecked(true);
    file->addSeparator();
    auto *sub = file->addMenu("Recent");
    sub->addAction("notes.txt");
    file->addAction("Quit");
    mb->addMenu("&Edit");
    mb->addMenu("&View");
    mb->addMenu("&Help");

    auto *tb = win->addToolBar("Main");
    tb->setIconSize(QSize(16, 16));
    tb->addAction(QIcon::fromTheme("go-previous"), "Back");
    tb->addAction(QIcon::fromTheme("go-next"), "Forward");
    auto *tog = tb->addAction(QIcon::fromTheme("view-grid"), "Grid");
    tog->setCheckable(true);
    tog->setChecked(true);
    tb->addSeparator();
    auto *search = new QLineEdit;
    search->setPlaceholderText("Search…");
    search->setMaximumWidth(220);
    tb->addWidget(search);

    auto *central = new QWidget;
    auto *grid = new QGridLayout(central);
    grid->setSpacing(12);

    // --- Buttons column ---
    auto *g1 = new QGroupBox("Buttons");
    auto *v1 = new QVBoxLayout(g1);
    auto *b1 = new QPushButton("Button");
    auto *b2 = new QPushButton("Default");
    b2->setDefault(true);
    auto *b3 = new QPushButton("Toggled");
    b3->setCheckable(true);
    b3->setChecked(true);
    auto *b4 = new QPushButton("Disabled");
    b4->setEnabled(false);
    auto *b5 = new QPushButton("Menu");
    b5->setMenu(file);
    auto *t1 = new QToolButton;
    t1->setText("Flat tool");
    t1->setAutoRaise(true);
    auto *t2 = new QToolButton;
    t2->setText("Raised tool");
    for (auto *w : {static_cast<QWidget *>(b1), static_cast<QWidget *>(b2), static_cast<QWidget *>(b3),
                    static_cast<QWidget *>(b4), static_cast<QWidget *>(b5), static_cast<QWidget *>(t1),
                    static_cast<QWidget *>(t2)})
        v1->addWidget(w);
    v1->addStretch();
    grid->addWidget(g1, 0, 0);

    // --- Inputs column ---
    auto *g2 = new QGroupBox("Inputs");
    auto *v2 = new QVBoxLayout(g2);
    auto *le = new QLineEdit("Focused entry");
    auto *le2 = new QLineEdit;
    le2->setPlaceholderText("Placeholder");
    auto *le3 = new QLineEdit("Disabled");
    le3->setEnabled(false);
    auto *sp = new QSpinBox;
    sp->setValue(42);
    auto *cb = new QComboBox;
    cb->addItems({"Drop-down", "Second", "Third"});
    auto *cbe = new QComboBox;
    cbe->setEditable(true);
    cbe->addItems({"Editable combo", "Other"});
    for (auto *w : {static_cast<QWidget *>(le), static_cast<QWidget *>(le2), static_cast<QWidget *>(le3),
                    static_cast<QWidget *>(sp), static_cast<QWidget *>(cb), static_cast<QWidget *>(cbe)})
        v2->addWidget(w);
    v2->addStretch();
    grid->addWidget(g2, 0, 1);

    // --- Toggles column ---
    auto *g3 = new QGroupBox("Toggles");
    auto *v3 = new QVBoxLayout(g3);
    auto *c1 = new QCheckBox("Check box");
    auto *c2 = new QCheckBox("Checked");
    c2->setChecked(true);
    auto *c3 = new QCheckBox("Partially");
    c3->setTristate(true);
    c3->setCheckState(Qt::PartiallyChecked);
    auto *c4 = new QCheckBox("Disabled");
    c4->setChecked(true);
    c4->setEnabled(false);
    auto *r1 = new QRadioButton("Radio");
    auto *r2 = new QRadioButton("Selected radio");
    r2->setChecked(true);
    for (auto *w : {static_cast<QWidget *>(c1), static_cast<QWidget *>(c2), static_cast<QWidget *>(c3),
                    static_cast<QWidget *>(c4), static_cast<QWidget *>(r1), static_cast<QWidget *>(r2)})
        v3->addWidget(w);
    auto *sl = new QSlider(Qt::Horizontal);
    sl->setValue(60);
    v3->addWidget(sl);
    auto *pb = new QProgressBar;
    pb->setValue(65);
    pb->setTextVisible(false);
    v3->addWidget(pb);
    auto *pb2 = new QProgressBar;
    pb2->setValue(30);
    v3->addWidget(pb2);
    v3->addStretch();
    grid->addWidget(g3, 0, 2);

    // --- Tabs + views ---
    auto *tabs = new QTabWidget;
    auto *tree = new QTreeWidget;
    tree->setHeaderLabels({"Name", "Size", "Modified"});
    for (int i = 0; i < 12; ++i) {
        auto *it = new QTreeWidgetItem(tree, {QString("Folder %1").arg(i), QString("%1 items").arg(i * 3), "Today"});
        it->setIcon(0, QIcon::fromTheme("folder"));
        new QTreeWidgetItem(it, {"child.txt", "4 KB", "Yesterday"});
    }
    tree->expandItem(tree->topLevelItem(1));
    tree->setCurrentItem(tree->topLevelItem(2));
    tree->topLevelItem(2)->setSelected(true);
    tabs->addTab(tree, "Files");
    auto *te = new QTextEdit;
    te->setPlainText(QString("The quick brown fox jumps over the lazy dog.\n").repeated(30));
    tabs->addTab(te, "Text");
    tabs->addTab(new QWidget, "Empty");
    tabs->setTabsClosable(true);
    grid->addWidget(tabs, 1, 0, 1, 2);

    auto *list = new QListWidget;
    for (int i = 0; i < 20; ++i)
        list->addItem(QString("List row %1").arg(i + 1));
    list->setCurrentRow(1);
    grid->addWidget(list, 1, 2);

    win->setCentralWidget(central);
    win->statusBar()->showMessage("Ready");
    win->resize(900, 680);
    le->setFocus();
    return win;
}

// Paint interaction states (hover / pressed / focus) through QStyle directly,
// since an offscreen grab cannot hover anything.
static QImage statesSheet()
{
    const int W = 760, H = 260;
    QImage img(W, H, QImage::Format_ARGB32_Premultiplied);
    img.fill(qApp->palette().color(QPalette::Window));
    QPainter p(&img);
    QStyle *st = qApp->style();
    QPushButton refBtn("x");
    QToolButton refTool;
    refTool.setAutoRaise(true);
    QCheckBox refChk("x");
    QTreeWidget refTree;

    struct S { const char *name; QStyle::State s; };
    const S states[] = {
        {"normal", QStyle::State_None},
        {"hover", QStyle::State_MouseOver},
        {"pressed", QStyle::State_Sunken | QStyle::State_MouseOver},
        {"checked", QStyle::State_On},
        {"focus", QStyle::State_HasFocus | QStyle::State_KeyboardFocusChange},
    };
    int x = 10;
    for (const auto &s : states) {
        QStyleOptionButton b;
        b.initFrom(&refBtn);
        b.state = QStyle::State_Enabled | QStyle::State_Active | QStyle::State_Raised | s.s;
        b.rect = QRect(x, 10, 120, 34);
        b.text = s.name;
        st->drawControl(QStyle::CE_PushButton, &b, &p, &refBtn);

        QStyleOptionToolButton t;
        t.initFrom(&refTool);
        t.state = QStyle::State_Enabled | QStyle::State_Active | QStyle::State_AutoRaise | s.s;
        t.rect = QRect(x, 54, 120, 34);
        t.text = QString("flat ") + s.name;
        t.toolButtonStyle = Qt::ToolButtonTextOnly;
        t.subControls = QStyle::SC_ToolButton;
        t.activeSubControls = (s.s & QStyle::State_Sunken) ? QStyle::SC_ToolButton : QStyle::SC_None;
        st->drawComplexControl(QStyle::CC_ToolButton, &t, &p, &refTool);

        QStyleOptionButton c;
        c.initFrom(&refChk);
        c.state = QStyle::State_Enabled | QStyle::State_Active | s.s;
        if (!(s.s & QStyle::State_On))
            c.state |= QStyle::State_Off;
        c.rect = QRect(x, 98, 120, 24);
        c.text = s.name;
        st->drawControl(QStyle::CE_CheckBox, &c, &p, &refChk);

        QStyleOptionViewItem v;
        v.initFrom(&refTree);
        v.state = QStyle::State_Enabled | QStyle::State_Active | s.s;
        if (s.s & QStyle::State_On)
            v.state |= QStyle::State_Selected;
        v.rect = QRect(x, 132, 120, 30);
        v.text = s.name;
        v.features = QStyleOptionViewItem::HasDisplay;
        v.viewItemPosition = QStyleOptionViewItem::OnlyOne;
        st->drawControl(QStyle::CE_ItemViewItem, &v, &p, &refTree);

        QStyleOptionTab tab;
        tab.state = QStyle::State_Enabled | QStyle::State_Active | s.s;
        if (s.s & QStyle::State_On)
            tab.state |= QStyle::State_Selected;
        tab.rect = QRect(x, 172, 120, 34);
        tab.text = s.name;
        tab.shape = QTabBar::RoundedNorth;
        tab.position = QStyleOptionTab::Middle;
        tab.palette = qApp->palette();
        tab.fontMetrics = QFontMetrics(qApp->font());
        st->drawControl(QStyle::CE_TabBarTab, &tab, &p, nullptr);

        QStyleOptionMenuItem mi;
        mi.state = QStyle::State_Enabled | QStyle::State_Active | s.s;
        if (s.s & (QStyle::State_MouseOver))
            mi.state |= QStyle::State_Selected;
        mi.menuItemType = QStyleOptionMenuItem::Normal;
        mi.rect = QRect(x, 216, 120, 32);
        mi.text = QString("menu ") + s.name;
        mi.palette = qApp->palette();
        mi.fontMetrics = QFontMetrics(qApp->font());
        mi.maxIconWidth = 0;
        st->drawControl(QStyle::CE_MenuItem, &mi, &p, nullptr);
        x += 150;
    }
    return img;
}

// Mimics Prism Launcher's HintOverrideProxyStyle, which turns combo menus off.
class NoComboPopupStyle : public QProxyStyle
{
public:
    using QProxyStyle::QProxyStyle;
    int styleHint(StyleHint h, const QStyleOption *o, const QWidget *w, QStyleHintReturn *r) const override
    {
        if (h == SH_ComboBox_Popup)
            return 0;
        return QProxyStyle::styleHint(h, o, w, r);
    }
};

int main(int argc, char **argv)
{
    QApplication app(argc, argv);
    if (app.arguments().contains("--no-combo-popup"))
        QApplication::setStyle(new NoComboPopupStyle(QStyleFactory::create(QApplication::style()->name())));
    QString shot;
    const auto args = app.arguments();
    int i = args.indexOf("--shot");
    if (i >= 0 && i + 1 < args.size())
        shot = args.at(i + 1);

    QWidget *w = buildGallery();
    w->show();
    if (shot.isEmpty())
        return app.exec();

    QTimer::singleShot(300, [&]() {
        w->activateWindow();
        QApplication::processEvents();
        w->grab().save(shot);
        // popup menu, rendered on its own
        auto *mw = static_cast<QMainWindow *>(w);
        QMenu *m = mw->menuBar()->actions().first()->menu();
        m->popup(QPoint(40, 40));
        QApplication::processEvents();
        m->setActiveAction(m->actions().at(1));
        QApplication::processEvents();
        QString base = shot;
        base.chop(4);
        m->grab().save(base + "-menu.png");
        m->hide();
        statesSheet().save(base + "-states.png");
        // combo popup
        if (auto *combo = mw->centralWidget()->findChild<QComboBox *>()) {
            combo->showPopup();
            QApplication::processEvents();
            if (qEnvironmentVariableIsSet("ADWAIQTA_DEBUG"))
                fprintf(stderr, "font=%s px=%d fmh=%d row0=%d dpr=%.2f\n",
                        qPrintable(combo->font().family()), combo->font().pixelSize(),
                        combo->fontMetrics().height(), combo->view()->sizeHintForRow(0),
                        combo->devicePixelRatioF());
            if (auto *view = combo->view())
                view->window()->grab().save(base + "-combo.png");
            combo->hidePopup();
            // same combo with a plain item delegate, like many apps (e.g. Prism Launcher) use
            combo->setItemDelegate(new QStyledItemDelegate(combo));
            combo->showPopup();
            QApplication::processEvents();
            combo->view()->window()->grab().save(base + "-combo-delegate.png");
            combo->hidePopup();
        }
        app.quit();
    });
    return app.exec();
}
