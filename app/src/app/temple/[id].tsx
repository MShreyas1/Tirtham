import React from 'react';
import { StyleSheet, View, ScrollView, Image, ActivityIndicator } from 'react-native';
import { Text, Button, Chip, FAB, useTheme } from 'react-native-paper';
import { useLocalSearchParams, useRouter, Stack } from 'expo-router';
import { MaterialCommunityIcons } from '@expo/vector-icons';
import { ReviewCard } from '../../components/ReviewCard';
import { TEMPLES, REVIEWS } from '../../data/mockData';
import { USE_REAL_API } from '../../constants';
import { useTemple } from '../../hooks/useTemple';

export default function TempleDetailScreen() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const router = useRouter();
  const theme = useTheme();

  const apiResult = useTemple(USE_REAL_API ? id : undefined);

  const temple = USE_REAL_API ? apiResult.temple : TEMPLES.find((t) => t.id === id);
  const reviews = USE_REAL_API ? apiResult.reviews : REVIEWS.filter((r) => r.templeId === id);

  if (USE_REAL_API && apiResult.loading) {
    return (
      <View style={styles.notFound}>
        <ActivityIndicator size="large" color={theme.colors.primary} />
      </View>
    );
  }

  if (!temple) {
    return (
      <View style={styles.notFound}>
        <Text>Temple not found</Text>
      </View>
    );
  }

  return (
    <>
      <Stack.Screen options={{ title: temple.name }} />
      <View style={styles.container}>
        <ScrollView showsVerticalScrollIndicator={false}>
          <Image source={{ uri: temple.imageUrl }} style={styles.image} />

          <View style={styles.content}>
            <Text variant="headlineSmall" style={styles.name}>
              {temple.name}
            </Text>

            <View style={styles.infoRow}>
              <MaterialCommunityIcons
                name="map-marker"
                size={18}
                color={theme.colors.primary}
              />
              <Text variant="bodyMedium" style={styles.location}>
                {temple.location}, {temple.state}
              </Text>
            </View>

            <View style={styles.infoRow}>
              <MaterialCommunityIcons name="om" size={18} color={theme.colors.primary} />
              <Text variant="bodyMedium" style={styles.location}>
                {temple.deity}
              </Text>
            </View>

            <View style={styles.ratingRow}>
              <MaterialCommunityIcons name="star" size={22} color="#FF8F00" />
              <Text variant="titleMedium" style={styles.ratingText}>
                {temple.rating}
              </Text>
              <Text variant="bodyMedium" style={styles.reviewCount}>
                ({temple.reviewCount} reviews)
              </Text>
            </View>

            <View style={styles.tags}>
              {temple.tags.map((tag) => (
                <Chip
                  key={tag}
                  compact
                  style={{ backgroundColor: theme.colors.tertiaryContainer }}
                >
                  {tag}
                </Chip>
              ))}
            </View>

            <Text variant="titleMedium" style={styles.sectionTitle}>
              About
            </Text>
            <Text variant="bodyMedium" style={styles.description}>
              {temple.description}
            </Text>

            <View style={styles.reviewsHeader}>
              <Text variant="titleMedium" style={styles.sectionTitle}>
                Reviews ({reviews.length})
              </Text>
            </View>
          </View>

          {reviews.length > 0 ? (
            reviews.map((review) => (
              <ReviewCard key={review.id} review={review} />
            ))
          ) : (
            <View style={styles.noReviews}>
              <MaterialCommunityIcons
                name="message-text-outline"
                size={40}
                color="#CCC"
              />
              <Text variant="bodyMedium" style={styles.noReviewsText}>
                No reviews yet. Be the first!
              </Text>
            </View>
          )}

          <View style={{ height: 80 }} />
        </ScrollView>

        <FAB
          icon="pencil"
          label="Write Review"
          style={[styles.fab, { backgroundColor: theme.colors.primary }]}
          color="#FFFFFF"
          onPress={() => router.push({ pathname: '/temple/review', params: { templeId: id, templeName: temple.name } })}
        />
      </View>
    </>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F5F5F5',
  },
  notFound: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  image: {
    width: '100%',
    height: 250,
  },
  content: {
    padding: 16,
  },
  name: {
    fontWeight: '700',
    marginBottom: 8,
  },
  infoRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    marginBottom: 4,
  },
  location: {
    color: '#555',
  },
  ratingRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginTop: 8,
    marginBottom: 12,
  },
  ratingText: {
    fontWeight: '700',
    marginLeft: 4,
  },
  reviewCount: {
    color: '#888',
    marginLeft: 6,
  },
  tags: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginBottom: 20,
  },
  sectionTitle: {
    fontWeight: '700',
    marginBottom: 8,
    color: '#333',
  },
  description: {
    color: '#555',
    lineHeight: 22,
    marginBottom: 20,
  },
  reviewsHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  noReviews: {
    alignItems: 'center',
    paddingVertical: 32,
    gap: 8,
  },
  noReviewsText: {
    color: '#999',
  },
  fab: {
    position: 'absolute',
    right: 16,
    bottom: 16,
    borderRadius: 28,
  },
});
