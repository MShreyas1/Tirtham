import React from 'react';
import { StyleSheet, View } from 'react-native';
import { Text } from 'react-native-paper';
import { MaterialCommunityIcons } from '@expo/vector-icons';

export default function SavedScreen() {
  return (
    <View style={styles.container}>
      <View style={styles.empty}>
        <MaterialCommunityIcons name="bookmark-outline" size={64} color="#DDD" />
        <Text variant="titleMedium" style={styles.title}>
          No saved temples yet
        </Text>
        <Text variant="bodyMedium" style={styles.subtitle}>
          Bookmark temples you want to visit and they'll appear here
        </Text>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
    justifyContent: 'center',
  },
  empty: {
    alignItems: 'center',
    paddingHorizontal: 40,
    gap: 8,
  },
  title: {
    fontWeight: '600',
    color: '#666',
    marginTop: 8,
  },
  subtitle: {
    color: '#999',
    textAlign: 'center',
  },
});
