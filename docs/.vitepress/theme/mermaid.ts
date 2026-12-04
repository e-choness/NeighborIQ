/**
 * Mermaid settings for theme/components/Mermaid.vue. darkTheme is our own key: the
 * component picks it in dark mode and removes it before calling mermaid.initialize.
 */
export const mermaidConfig = {
  look: 'neo',
  theme: 'redux-color',
  darkTheme: 'redux-dark-color',
  themeVariables: { fontFamily: "'Geist Variable', ui-sans-serif, system-ui, sans-serif" },
} as const
