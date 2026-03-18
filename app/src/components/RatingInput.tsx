import React from 'react';
import { StyleSheet, View, Pressable } from 'react-native';
import { Text } from 'react-native-paper';
import { MaterialCommunityIcons } from '@expo/vector-icons';

interface RatingInputProps {
  label: string;
  value: number;
  onChange: (value: number) => void;
  icon?: string;
}

export function RatingInput({ label, value, onChange, icon }: RatingInputProps) {
  return (
    <View style={styles.container}>
      <View style={styles.labelRow}>
        {icon && (
          <MaterialCommunityIcons name={icon as any} size={18} color="#666" />
        )}
        <Text variant="bodyMedium" style={styles.label}>
          {label}
        </Text>
      </View>
      <View style={styles.stars}>
        {[1, 2, 3, 4, 5].map((star) => (
          <Pressable key={star} onPress={() => onChange(star)}>
            <MaterialCommunityIcons
              name={star <= value ? 'star' : 'star-outline'}
              size={32}
              color="#FF8F00"
            />
          </Pressable>
        ))}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    marginBottom: 16,
  },
  labelRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    marginBottom: 6,
  },
  label: {
    fontWeight: '500',
    color: '#333',
  },
  stars: {
    flexDirection: 'row',
    gap: 4,
  },
});
