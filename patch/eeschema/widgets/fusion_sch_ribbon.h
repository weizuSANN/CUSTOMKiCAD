/*
 * Fusion Electronics-style Native 6-Tab Ribbon Bar for KiCad 10 Eeschema
 * Licensed under GPL-3.0-or-later (matching KiCad)
 */

#ifndef FUSION_SCH_RIBBON_H
#define FUSION_SCH_RIBBON_H

#include <wx/panel.h>
#include <string>
#include <vector>

class wxSimplebook;
class wxButton;
class TOOL_MANAGER;
enum class BITMAPS : unsigned int;

class FUSION_SCH_RIBBON : public wxPanel
{
public:
    FUSION_SCH_RIBBON( wxWindow* aParent, TOOL_MANAGER* aToolManager );
    ~FUSION_SCH_RIBBON() override = default;

    void SelectTab( size_t aIndex );

private:
    struct CMD_SPEC
    {
        BITMAPS     icon;
        wxString    title;
        wxString    desc;
        std::string action;
    };

    struct GROUP_SPEC
    {
        wxString              label;
        std::vector<CMD_SPEC> buttons;
        std::vector<CMD_SPEC> dropdown;
    };

    struct TAB_SPEC
    {
        wxString                name;
        bool                    isKiCadTab;
        std::vector<GROUP_SPEC> groups;
    };

    void      buildUI();
    wxWindow* buildTabPage( const std::vector<GROUP_SPEC>& aGroups );
    void      runAction( const std::string& aAction );
    void      updateTabStyles();

    TOOL_MANAGER*          m_toolManager;
    wxSimplebook*          m_book = nullptr;
    std::vector<wxButton*> m_tabButtons;
    std::vector<bool>      m_isKiCadTab;
    size_t                 m_activeTab = 0;
};

#endif // FUSION_SCH_RIBBON_H
