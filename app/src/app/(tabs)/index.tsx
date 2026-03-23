import React, { useState } from 'react';
import { StyleSheet, View, FlatList, ActivityIndicator } from 'react-native';
import { Searchbar, Text, useTheme } from 'react-native-paper';
import { useRouter } from 'expo-router';
import { TempleCard } from '../../components/TempleCard';
import { TEMPLES } from '../../data/mockData';
import { Temple } from '../../types';
import { USE_REAL_API } from '../../constants';
import { useTemples } from '../../hooks/useTemples';

export default function ExploreScreen() {
  const [searchQuery, setSearchQuery] = useState('');
  const router = useRouter();
  const theme = useTheme();

  const apiResult = useTemples(USE_REAL_API ? searchQuery : undefined);

  const filteredTemples = USE_REAL_API
    ? apiResult.temples
    : TEMPLES.filter(
        (t) =>
          t.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
          t.city.toLowerCase().includes(searchQuery.toLowerCase()) ||
          t.state.toLowerCase().includes(searchQuery.toLowerCase()) ||
          t.deity.toLowerCase().includes(searchQuery.toLowerCase())
      );

  const handleTemplePress = (temple: Temple) => {
    router.push(`/temple/${temple.id}`);
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text variant="headlineSmall" style={styles.greeting}>
          Namaste! 🙏
        </Text>
        <Text variant="bodyMedium" style={styles.subtitle}>
          Discover temples and share your experience
        </Text>
        <Searchbar
          placeholder="Search temples, cities, deities..."
          onChangeText={setSearchQuery}
          value={searchQuery}
          style={styles.searchBar}
          inputStyle={styles.searchInput}
        />
      </View>

      {USE_REAL_API && apiResult.loading ? (
        <View style={styles.empty}>
          <ActivityIndicator size="large" color={theme.colors.primary} />
        </View>
      ) : (
        <FlatList
          data={filteredTemples}
          keyExtractor={(item) => item.id}
          renderItem={({ item }) => (
            <TempleCard temple={item} onPress={handleTemplePress} />
          )}
          contentContainerStyle={styles.list}
          showsVerticalScrollIndicator={false}
          ListEmptyComponent={
            <View style={styles.empty}>
              <Text variant="bodyLarge" style={styles.emptyText}>
                {USE_REAL_API && apiResult.error ? apiResult.error : 'No temples found'}
              </Text>
            </View>
          }
        />
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
  },
  header: {
    backgroundColor: '#E65100',
    paddingHorizontal: 16,
    paddingTop: 8,
    paddingBottom: 20,
    borderBottomLeftRadius: 24,
    borderBottomRightRadius: 24,
  },
  greeting: {
    color: '#FFFFFF',
    fontWeight: '700',
  },
  subtitle: {
    color: '#FFE0B2',
    marginBottom: 12,
  },
  searchBar: {
    borderRadius: 12,
    elevation: 0,
    backgroundColor: '#FFFFFF',
  },
  searchInput: {
    fontSize: 14,
  },
  list: {
    paddingTop: 8,
    paddingBottom: 20,
  },
  empty: {
    alignItems: 'center',
    paddingTop: 40,
  },
  emptyText: {
    color: '#888',
  },
});
