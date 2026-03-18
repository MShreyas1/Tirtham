import { MD3LightTheme, configureFonts } from 'react-native-paper';

const fontConfig = {
  displayLarge: { fontFamily: 'System', fontWeight: '700' as const },
  displayMedium: { fontFamily: 'System', fontWeight: '600' as const },
  titleLarge: { fontFamily: 'System', fontWeight: '600' as const },
  titleMedium: { fontFamily: 'System', fontWeight: '500' as const },
  bodyLarge: { fontFamily: 'System', fontWeight: '400' as const },
  bodyMedium: { fontFamily: 'System', fontWeight: '400' as const },
  labelLarge: { fontFamily: 'System', fontWeight: '500' as const },
};

export const theme = {
  ...MD3LightTheme,
  colors: {
    ...MD3LightTheme.colors,
    primary: '#E65100',
    primaryContainer: '#FFE0B2',
    secondary: '#795548',
    secondaryContainer: '#D7CCC8',
    tertiary: '#FF8F00',
    tertiaryContainer: '#FFF3E0',
    surface: '#FFFBFE',
    surfaceVariant: '#FFF8E1',
    background: '#FFFBFE',
    error: '#BA1A1A',
    onPrimary: '#FFFFFF',
    onPrimaryContainer: '#3E2723',
    onSecondary: '#FFFFFF',
    onSecondaryContainer: '#3E2723',
    onSurface: '#1C1B1F',
    onSurfaceVariant: '#49454F',
    outline: '#BDB5A0',
  },
  fonts: configureFonts({ config: fontConfig }),
};

export type AppTheme = typeof theme;
