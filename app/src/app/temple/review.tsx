import React, { useState } from 'react';
import { StyleSheet, View, ScrollView, Alert } from 'react-native';
import {
  Text,
  TextInput,
  Button,
  SegmentedButtons,
  useTheme,
} from 'react-native-paper';
import { useLocalSearchParams, useRouter, Stack } from 'expo-router';
import { RatingInput } from '../../components/RatingInput';
import { CrowdLevel } from '../../types';
import { USE_REAL_API } from '../../constants';
import { useAuth } from '../../context/AuthContext';
import { postReview } from '../../api/reviews';

export default function WriteReviewScreen() {
  const { templeId, templeName } = useLocalSearchParams<{
    templeId: string;
    templeName: string;
  }>();
  const router = useRouter();
  const theme = useTheme();
  const { token } = useAuth();

  const [rating, setRating] = useState(0);
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [crowdLevel, setCrowdLevel] = useState<CrowdLevel>('moderate');
  const [cleanliness, setCleanliness] = useState(0);
  const [accessibility, setAccessibility] = useState(0);

  const handleSubmit = () => {
    if (rating === 0) {
      Alert.alert('Rating Required', 'Please rate your overall experience.');
      return;
    }
    if (!title.trim()) {
      Alert.alert('Title Required', 'Please add a title for your review.');
      return;
    }
    if (!body.trim()) {
      Alert.alert('Review Required', 'Please write about your experience.');
      return;
    }

    if (USE_REAL_API && token && templeId) {
      postReview(
        templeId,
        {
          rating,
          title: title.trim(),
          body: body.trim(),
          crowdLevel,
          cleanliness: cleanliness || 3,
          accessibility: accessibility || 3,
        },
        token,
      )
        .then(() => {
          Alert.alert('Thank you!', 'Your review has been submitted.', [
            { text: 'OK', onPress: () => router.back() },
          ]);
        })
        .catch((err) => {
          Alert.alert('Error', err.message ?? 'Failed to submit review');
        });
      return;
    }

    Alert.alert('Thank you!', 'Your review has been submitted.', [
      { text: 'OK', onPress: () => router.back() },
    ]);
  };

  return (
    <>
      <Stack.Screen
        options={{ title: `Review: ${templeName ?? 'Temple'}` }}
      />
      <ScrollView style={styles.container} contentContainerStyle={styles.content}>
        <Text variant="titleMedium" style={styles.templeName}>
          {templeName}
        </Text>

        <RatingInput
          label="Overall Experience"
          value={rating}
          onChange={setRating}
          icon="star"
        />

        <TextInput
          label="Review Title"
          value={title}
          onChangeText={setTitle}
          mode="outlined"
          style={styles.input}
          placeholder="Summarize your visit in a few words"
          outlineColor="#DDD"
          activeOutlineColor={theme.colors.primary}
        />

        <TextInput
          label="Your Experience"
          value={body}
          onChangeText={setBody}
          mode="outlined"
          multiline
          numberOfLines={5}
          style={[styles.input, styles.textArea]}
          placeholder="Tell others about your visit — what stood out, tips for future visitors..."
          outlineColor="#DDD"
          activeOutlineColor={theme.colors.primary}
        />

        <Text variant="titleSmall" style={styles.sectionLabel}>
          How crowded was it?
        </Text>
        <SegmentedButtons
          value={crowdLevel}
          onValueChange={(value) => setCrowdLevel(value as CrowdLevel)}
          buttons={[
            { value: 'low', label: 'Low' },
            { value: 'moderate', label: 'Moderate' },
            { value: 'high', label: 'High' },
            { value: 'very_high', label: 'Packed' },
          ]}
          style={styles.segmented}
        />

        <RatingInput
          label="Cleanliness"
          value={cleanliness}
          onChange={setCleanliness}
          icon="broom"
        />

        <RatingInput
          label="Accessibility"
          value={accessibility}
          onChange={setAccessibility}
          icon="wheelchair-accessibility"
        />

        <Button
          mode="contained"
          onPress={handleSubmit}
          style={styles.submitButton}
          contentStyle={styles.submitContent}
          labelStyle={styles.submitLabel}
        >
          Submit Review
        </Button>
      </ScrollView>
    </>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#FFFFFF',
  },
  content: {
    padding: 20,
    paddingBottom: 40,
  },
  templeName: {
    fontWeight: '600',
    color: '#E65100',
    marginBottom: 20,
  },
  input: {
    marginBottom: 16,
    backgroundColor: '#FFFFFF',
  },
  textArea: {
    minHeight: 120,
  },
  sectionLabel: {
    fontWeight: '600',
    marginBottom: 8,
    color: '#333',
  },
  segmented: {
    marginBottom: 20,
  },
  submitButton: {
    marginTop: 12,
    borderRadius: 12,
    backgroundColor: '#E65100',
  },
  submitContent: {
    height: 52,
  },
  submitLabel: {
    fontSize: 16,
    fontWeight: '600',
  },
});
