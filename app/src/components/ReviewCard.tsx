import React from 'react';
import { StyleSheet, View } from 'react-native';
import { Card, Text, Avatar, useTheme } from 'react-native-paper';
import { MaterialCommunityIcons } from '@expo/vector-icons';
import { Review, CROWD_LABELS } from '../types';

interface ReviewCardProps {
  review: Review;
}

function StarRating({ rating }: { rating: number }) {
  return (
    <View style={styles.stars}>
      {[1, 2, 3, 4, 5].map((star) => (
        <MaterialCommunityIcons
          key={star}
          name={star <= rating ? 'star' : 'star-outline'}
          size={16}
          color="#FF8F00"
        />
      ))}
    </View>
  );
}

function CrowdBadge({ level }: { level: Review['crowdLevel'] }) {
  const colors: Record<string, string> = {
    low: '#4CAF50',
    moderate: '#FF9800',
    high: '#F44336',
    very_high: '#B71C1C',
  };

  return (
    <View style={[styles.crowdBadge, { backgroundColor: colors[level] + '20' }]}>
      <MaterialCommunityIcons
        name="account-group"
        size={14}
        color={colors[level]}
      />
      <Text style={[styles.crowdText, { color: colors[level] }]}>
        {CROWD_LABELS[level]}
      </Text>
    </View>
  );
}

export function ReviewCard({ review }: ReviewCardProps) {
  const theme = useTheme();
  const initials = review.userName
    .split(' ')
    .map((n) => n[0])
    .join('');

  return (
    <Card style={styles.card} mode="elevated">
      <Card.Content>
        <View style={styles.header}>
          <Avatar.Text size={40} label={initials} style={{ backgroundColor: theme.colors.primary }} />
          <View style={styles.headerText}>
            <Text variant="titleSmall">{review.userName}</Text>
            <View style={styles.ratingDate}>
              <StarRating rating={review.rating} />
              <Text variant="bodySmall" style={styles.date}>
                {review.visitDate}
              </Text>
            </View>
          </View>
        </View>

        <Text variant="titleSmall" style={styles.title}>
          {review.title}
        </Text>
        <Text variant="bodyMedium" style={styles.body}>
          {review.body}
        </Text>

        <View style={styles.badges}>
          <CrowdBadge level={review.crowdLevel} />
          <View style={styles.metricBadge}>
            <MaterialCommunityIcons name="broom" size={14} color="#666" />
            <Text style={styles.metricText}>Cleanliness: {review.cleanliness}/5</Text>
          </View>
          <View style={styles.metricBadge}>
            <MaterialCommunityIcons name="wheelchair-accessibility" size={14} color="#666" />
            <Text style={styles.metricText}>Access: {review.accessibility}/5</Text>
          </View>
        </View>

        <View style={styles.footer}>
          <MaterialCommunityIcons name="thumb-up-outline" size={16} color="#888" />
          <Text variant="bodySmall" style={styles.helpful}>
            {review.helpful} found this helpful
          </Text>
        </View>
      </Card.Content>
    </Card>
  );
}

const styles = StyleSheet.create({
  card: {
    marginHorizontal: 16,
    marginVertical: 6,
    borderRadius: 12,
    backgroundColor: '#FFFFFF',
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 10,
  },
  headerText: {
    marginLeft: 12,
    flex: 1,
  },
  ratingDate: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    marginTop: 2,
  },
  stars: {
    flexDirection: 'row',
  },
  date: {
    color: '#888',
  },
  title: {
    fontWeight: '600',
    marginBottom: 4,
  },
  body: {
    color: '#444',
    lineHeight: 20,
    marginBottom: 10,
  },
  badges: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
    marginBottom: 10,
  },
  crowdBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
    gap: 4,
  },
  crowdText: {
    fontSize: 12,
    fontWeight: '500',
  },
  metricBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#F5F5F5',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
    gap: 4,
  },
  metricText: {
    fontSize: 12,
    color: '#666',
  },
  footer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingTop: 8,
    borderTopWidth: 1,
    borderTopColor: '#F0F0F0',
  },
  helpful: {
    color: '#888',
  },
});
