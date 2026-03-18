import React from 'react';
import { StyleSheet, View, ScrollView } from 'react-native';
import { Avatar, Text, Card, Button, Divider, useTheme } from 'react-native-paper';
import { MaterialCommunityIcons } from '@expo/vector-icons';

export default function ProfileScreen() {
  const theme = useTheme();

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.content}>
      <View style={styles.profileHeader}>
        <Avatar.Text size={80} label="SM" style={{ backgroundColor: theme.colors.primary }} />
        <Text variant="headlineSmall" style={styles.name}>
          Shreyas M
        </Text>
        <Text variant="bodyMedium" style={styles.email}>
          shreyas@example.com
        </Text>
      </View>

      <View style={styles.statsRow}>
        <View style={styles.stat}>
          <Text variant="headlineMedium" style={[styles.statNumber, { color: theme.colors.primary }]}>
            12
          </Text>
          <Text variant="bodySmall" style={styles.statLabel}>
            Temples Visited
          </Text>
        </View>
        <View style={styles.statDivider} />
        <View style={styles.stat}>
          <Text variant="headlineMedium" style={[styles.statNumber, { color: theme.colors.primary }]}>
            8
          </Text>
          <Text variant="bodySmall" style={styles.statLabel}>
            Reviews
          </Text>
        </View>
        <View style={styles.statDivider} />
        <View style={styles.stat}>
          <Text variant="headlineMedium" style={[styles.statNumber, { color: theme.colors.primary }]}>
            45
          </Text>
          <Text variant="bodySmall" style={styles.statLabel}>
            Helpful
          </Text>
        </View>
      </View>

      <Card style={styles.menuCard} mode="elevated">
        <Card.Content>
          {[
            { icon: 'history', label: 'Visit History' },
            { icon: 'pencil', label: 'My Reviews' },
            { icon: 'cog', label: 'Settings' },
            { icon: 'help-circle', label: 'Help & Support' },
            { icon: 'information', label: 'About Tirtham' },
          ].map((item, index) => (
            <React.Fragment key={item.label}>
              <View style={styles.menuItem}>
                <MaterialCommunityIcons
                  name={item.icon as any}
                  size={22}
                  color="#666"
                />
                <Text variant="bodyLarge" style={styles.menuLabel}>
                  {item.label}
                </Text>
                <MaterialCommunityIcons name="chevron-right" size={22} color="#CCC" />
              </View>
              {index < 4 && <Divider />}
            </React.Fragment>
          ))}
        </Card.Content>
      </Card>

      <Button
        mode="outlined"
        style={styles.signOutButton}
        textColor="#999"
      >
        Sign Out
      </Button>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
  },
  content: {
    paddingBottom: 40,
  },
  profileHeader: {
    alignItems: 'center',
    paddingTop: 32,
    paddingBottom: 24,
  },
  name: {
    fontWeight: '700',
    marginTop: 12,
  },
  email: {
    color: '#888',
    marginTop: 2,
  },
  statsRow: {
    flexDirection: 'row',
    backgroundColor: '#FFFFFF',
    marginHorizontal: 16,
    borderRadius: 16,
    paddingVertical: 20,
    elevation: 1,
    marginBottom: 16,
  },
  stat: {
    flex: 1,
    alignItems: 'center',
  },
  statNumber: {
    fontWeight: '700',
  },
  statLabel: {
    color: '#888',
    marginTop: 2,
  },
  statDivider: {
    width: 1,
    backgroundColor: '#EEE',
  },
  menuCard: {
    marginHorizontal: 16,
    borderRadius: 16,
    backgroundColor: '#FFFFFF',
  },
  menuItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 14,
    gap: 12,
  },
  menuLabel: {
    flex: 1,
    color: '#333',
  },
  signOutButton: {
    marginHorizontal: 16,
    marginTop: 24,
    borderColor: '#DDD',
    borderRadius: 12,
  },
});
