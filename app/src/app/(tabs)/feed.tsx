import React from 'react';
import { StyleSheet, View, FlatList, ActivityIndicator } from 'react-native';
import { Text, useTheme } from 'react-native-paper';
import { MaterialCommunityIcons } from '@expo/vector-icons';
import { ReviewCard } from '../../components/ReviewCard';
import { REVIEWS, TEMPLES } from '../../data/mockData';
import { USE_REAL_API } from '../../constants';
import { useFeedReviews } from '../../hooks/useReviews';

export default function FeedScreen() {
  const theme = useTheme();
  const apiResult = useFeedReviews();

  const reviewsWithTemple = USE_REAL_API
    ? apiResult.reviews
    : REVIEWS.map((review) => ({
        ...review,
        templeName: TEMPLES.find((t) => t.id === review.templeId)?.name ?? '',
      })).sort((a, b) => b.createdAt.localeCompare(a.createdAt));

  if (USE_REAL_API && apiResult.loading) {
    return (
      <View style={[styles.container, styles.center]}>
        <ActivityIndicator size="large" color={theme.colors.primary} />
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <FlatList
        data={reviewsWithTemple}
        keyExtractor={(item) => item.id}
        renderItem={({ item }) => (
          <View>
            <View style={styles.templeLabel}>
              <MaterialCommunityIcons
                name="temple-hindu"
                size={14}
                color={theme.colors.primary}
              />
              <Text variant="labelSmall" style={{ color: theme.colors.primary }}>
                {item.templeName}
              </Text>
            </View>
            <ReviewCard review={item} />
          </View>
        )}
        contentContainerStyle={styles.list}
        showsVerticalScrollIndicator={false}
        ListHeaderComponent={
          <View style={styles.header}>
            <Text variant="titleLarge" style={styles.title}>
              Community Reviews
            </Text>
            <Text variant="bodyMedium" style={styles.subtitle}>
              See what fellow devotees are saying
            </Text>
          </View>
        }
        ListEmptyComponent={
          <View style={styles.empty}>
            <MaterialCommunityIcons name="message-text-outline" size={48} color="#CCC" />
            <Text variant="bodyLarge" style={styles.emptyText}>
              No reviews yet
            </Text>
          </View>
        }
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
  },
  center: {
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    paddingHorizontal: 16,
    paddingTop: 16,
    paddingBottom: 8,
  },
  title: {
    fontWeight: '700',
    color: '#333',
  },
  subtitle: {
    color: '#888',
    marginTop: 2,
  },
  list: {
    paddingBottom: 20,
  },
  templeLabel: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    marginLeft: 20,
    marginTop: 8,
    marginBottom: -2,
  },
  empty: {
    alignItems: 'center',
    paddingTop: 60,
    gap: 12,
  },
  emptyText: {
    color: '#888',
  },
});
