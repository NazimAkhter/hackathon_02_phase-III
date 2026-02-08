"use client";

import React, { useState, useEffect } from "react";
import { useForm } from "react-hook-form";
import { Input } from "../ui/Input";
import { Button } from "../ui/Button";
import { motion } from "framer-motion";
import { useReducedMotion } from "@/hooks/useReducedMotion";

interface TaskEditFormProps {
  initialTitle: string;
  onSave: (title: string) => Promise<void>;
  onCancel: () => void;
}

interface EditFormData {
  title: string;
}

/**
 * Enhanced TaskEditForm component with validation animations
 *
 * Features:
 * - React Hook Form validation (title required, 1-500 characters)
 * - Shake animation on validation error
 * - Upgraded Input and Button components with design system tokens
 * - Loading state with spinner
 * - Respects prefers-reduced-motion
 * - Auto-focus on input field
 */
export function TaskEditForm({ initialTitle, onSave, onCancel }: TaskEditFormProps) {
  const [isSaving, setIsSaving] = useState(false);
  const [shouldShake, setShouldShake] = useState(false);
  const shouldReduceMotion = useReducedMotion();

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<EditFormData>({
    defaultValues: {
      title: initialTitle,
    },
  });

  // Trigger shake animation when validation errors occur
  useEffect(() => {
    if (errors.title) {
      setShouldShake(true);
      const timer = setTimeout(() => setShouldShake(false), 500);
      return () => clearTimeout(timer);
    }
  }, [errors.title]);

  const onSubmit = async (data: EditFormData) => {
    if (!data.title.trim()) {
      return;
    }

    try {
      setIsSaving(true);
      await onSave(data.title.trim());
    } catch (error) {
      console.error("Failed to save task:", error);
    } finally {
      setIsSaving(false);
    }
  };

  const shakeVariants = {
    shake: shouldReduceMotion
      ? {}
      : {
          x: [0, -10, 10, -10, 10, 0],
          transition: {
            duration: 0.4,
          },
        },
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="flex-1">
      <motion.div
        className="space-y-3"
        animate={shouldShake ? "shake" : ""}
        variants={shakeVariants}
      >
        <Input
          {...register("title", {
            required: "Title is required",
            minLength: {
              value: 1,
              message: "Title must be at least 1 character",
            },
            maxLength: {
              value: 500,
              message: "Title must not exceed 500 characters",
            },
          })}
          type="text"
          placeholder="Enter task title"
          error={errors.title?.message}
          fullWidth
          disabled={isSaving}
          autoFocus
          aria-label="Edit task title"
        />

        <div className="flex gap-2">
          <Button
            type="submit"
            variant="primary"
            size="md"
            loading={isSaving}
            disabled={isSaving}
          >
            Save
          </Button>
          <Button
            type="button"
            variant="secondary"
            size="md"
            onClick={onCancel}
            disabled={isSaving}
          >
            Cancel
          </Button>
        </div>
      </motion.div>
    </form>
  );
}
