import React from 'react';
import { StyleSheet, View, Image, Pressable } from 'react-native';
import { Card, Text, Chip, useTheme } from 'react-native-paper';
import { MaterialCommunityIcons } from '@expo/vector-icons';
import { Temple } from '../types';

interface TempleCardProps {
  temple: Temple;
  onPress: (temple: Temple) => void;
}

export function TempleCard({ temple, onPress }: TempleCardProps) {
  const theme = useTheme();

  return (
    <Pressable onPress={() => onPress(temple)}>
      <Card style={styles.card} mode="elevated">
        <Image source={{ uri: temple.imageUrl }} style={styles.image} />
        <Card.Content style={styles.content}>
          <Text variant="titleMedium" style={styles.name}>
            {temple.name}
          </Text>
          <View style={styles.locationRow}>
            <MaterialCommunityIcons
              name="map-marker"
              size={16}
              color={theme.colors.primary}
            />
            <Text variant="bodySmall" style={styles.location}>
              {temple.location}, {temple.state}
            </Text>
          </View>
          <View style={styles.ratingRow}>
            <MaterialCommunityIcons name="star" size={18} color="#FF8F00" />
            <Text variant="bodyMedium" style={styles.rating}>
              {temple.rating}
            </Text>
            <Text variant="bodySmall" style={styles.reviewCount}>
              ({temple.reviewCount} reviews)
            </Text>
          </View>
          <View style={styles.tags}>
            {temple.tags.slice(0, 3).map((tag) => (
              <Chip
                key={tag}
                compact
                style={[styles.tag, { backgroundColor: theme.colors.tertiaryContainer }]}
                textStyle={styles.tagText}
              >
                {tag}
              </Chip>
            ))}
          </View>
        </Card.Content>
      </Card>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  card: {
    marginHorizontal: 16,
    marginVertical: 8,
    borderRadius: 16,
    overflow: 'hidden',
    backgroundColor: '#FFFFFF',
  },
  image: {
    width: '100%',
    height: 180,
  },
  content: {
    paddingTop: 12,
    paddingBottom: 16,
  },
  name: {
    fontWeight: '600',
    marginBottom: 4,
  },
  locationRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 6,
  },
  location: {
    marginLeft: 4,
    color: '#666',
  },
  ratingRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 8,
  },
  rating: {
    fontWeight: '600',
    marginLeft: 4,
  },
  reviewCount: {
    marginLeft: 4,
    color: '#888',
  },
  tags: {
    flexDirection: 'row',
    gap: 6,
  },
  tag: {
    height: 28,
  },
  tagText: {
    fontSize: 11,
  },
});
