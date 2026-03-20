// LeveledLife Chronicle — Main App Component
// Version: v0.5.0
//
// Root component with navigation shell, page routing, and notification system.
// All pages are rendered inline (SPA without react-router for simplicity).

import React, { useState, useCallback } from "react";
import Navigation from "./components/Navigation";
import NotificationPopup from "./components/NotificationPopup";
import QuestionnaireModal from "./components/QuestionnaireModal";
import StatusPage from "./pages/StatusPage";
import SkillsPage from "./pages/SkillsPage";
import JournalPage from "./pages/JournalPage";
import AvatarOfficePage from "./pages/AvatarOfficePage";
import AchievementsPage from "./pages/AchievementsPage";
import ChroniclePage from "./pages/ChroniclePage";
import "./App.css";

/** Notification state for the popup queue */
interface Notification {
  id: number;
  type: "level-up" | "achievement" | "class-change" | "info";
  title: string;
  subtitle?: string;
}

/**
 * App — Root component that manages page navigation,
 * notifications, and modal state.
 */
const App: React.FC = () => {
  // Currently active page
  const [activePage, setActivePage] = useState("status");

  // Notification queue
  const [notifications, setNotifications] = useState<Notification[]>([]);
  let notifCounter = 0;

  // Questionnaire modal state
  const [questionnaireType, setQuestionnaireType] = useState<"daily" | "weekly" | null>(null);

  /**
   * Show a notification popup.
   * Multiple notifications stack — each auto-dismisses independently.
   */
  const showNotification = useCallback(
    (type: Notification["type"], title: string, subtitle?: string) => {
      const id = Date.now() + notifCounter++;
      setNotifications((prev) => [...prev, { id, type, title, subtitle }]);
    },
    []
  );

  /** Dismiss a specific notification by ID */
  const dismissNotification = useCallback((id: number) => {
    setNotifications((prev) => prev.filter((n) => n.id !== id));
  }, []);

  /** Open the questionnaire modal */
  const openQuestionnaire = useCallback((type: "daily" | "weekly") => {
    setQuestionnaireType(type);
  }, []);

  /** Handle questionnaire completion — show XP notification */
  const handleQuestionnaireComplete = useCallback(
    (xpEarned: number) => {
      setQuestionnaireType(null);
      showNotification("info", `Quest Complete!`, `Earned ${xpEarned} XP`);
    },
    [showNotification]
  );

  /** Render the active page component */
  const renderPage = () => {
    switch (activePage) {
      case "status":
        return <StatusPage onOpenQuestionnaire={openQuestionnaire} />;
      case "skills":
        return <SkillsPage />;
      case "journal":
        return <JournalPage />;
      case "avatar":
        return <AvatarOfficePage />;
      case "achievements":
        return <AchievementsPage />;
      case "chronicle":
        return <ChroniclePage />;
      default:
        return <StatusPage onOpenQuestionnaire={openQuestionnaire} />;
    }
  };

  return (
    <div className="app">
      {/* Notification Popups */}
      {notifications.map((notif, index) => (
        <div key={notif.id} style={{ position: "fixed", top: `${1.5 + index * 5}rem`, right: "1.5rem", zIndex: 1000 }}>
          <NotificationPopup
            type={notif.type}
            title={notif.title}
            subtitle={notif.subtitle}
            onDismiss={() => dismissNotification(notif.id)}
          />
        </div>
      ))}

      {/* Questionnaire Modal */}
      {questionnaireType && (
        <QuestionnaireModal
          type={questionnaireType}
          onClose={() => setQuestionnaireType(null)}
          onComplete={handleQuestionnaireComplete}
        />
      )}

      {/* Header */}
      <header className="app-header">
        <h1 className="app-title glow-text">LeveledLife Chronicle</h1>
      </header>

      {/* Main Content */}
      <main className="app-main">{renderPage()}</main>

      {/* Bottom Navigation */}
      <Navigation activePage={activePage} onNavigate={setActivePage} />
    </div>
  );
};

export default App;
