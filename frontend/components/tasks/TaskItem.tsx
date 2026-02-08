"use client";

import React, { useState } from "react";
import { Task } from "@/types/task";
import { TaskEditForm } from "./TaskEditForm";
import { TaskDeleteConfirm } from "./TaskDeleteConfirm";
import { Card } from "@/components/ui/card";
import { Button } from "@/components/ui/Button";
import { motion } from "framer-motion";
import { useReducedMotion } from "@/hooks/useReducedMotion";

interface TaskItemProps {
  task: Task;
  onToggleCompletion: (taskId: string, completed: boolean) => void;
  onUpdate: (taskId: string, title: string, completed: boolean) => Promise<void>;
  onDelete: (taskId: string) => Promise<void>;
  isPending?: boolean;
}

/**
 * Enhanced TaskItem Component - Behance Design System
 *
 * Displays a single task with completion checkbox, edit, and delete functionality.
 * Uses upgraded Card component with hover elevation and Button components.
 *
 * **Features:**
 * - Upgraded Card component with hover elevation
 * - Upgraded Button components for edit/delete actions
 * - Smooth transitions for hover states
 * - 44x44px minimum touch targets on mobile
 * - Visual distinction for completed tasks
 * - Inline editing and delete confirmation
 * - Respects prefers-reduced-motion
 *
 * @example
 * ```tsx
 * <TaskItem
 *   task={task}
 *   onToggleCompletion={handleToggle}
 *   onUpdate={handleUpdate}
 *   onDelete={handleDelete}
 *   isPending={false}
 * />
 * ```
 */
export function TaskItem({
  task,
  onToggleCompletion,
  onUpdate,
  onDelete,
  isPending = false,
}: TaskItemProps) {
  const prefersReducedMotion = useReducedMotion();
  const [isEditing, setIsEditing] = useState(false);
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleCheckboxChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    onToggleCompletion(task.id, e.target.checked);
  };

  const handleSaveEdit = async (newTitle: string) => {
    try {
      setError(null);
      await onUpdate(task.id, newTitle, task.completed);
      setIsEditing(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to update task");
    }
  };

  const handleCancelEdit = () => {
    setIsEditing(false);
    setError(null);
  };

  const handleDeleteClick = () => {
    setShowDeleteConfirm(true);
  };

  const handleConfirmDelete = async () => {
    try {
      setIsDeleting(true);
      setError(null);
      await onDelete(task.id);
      setShowDeleteConfirm(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete task");
      setIsDeleting(false);
    }
  };

  const handleCancelDelete = () => {
    setShowDeleteConfirm(false);
    setError(null);
  };

  if (isEditing) {
    return (
      <Card elevation="md" padding="md">
        <TaskEditForm
          initialTitle={task.title}
          onSave={handleSaveEdit}
          onCancel={handleCancelEdit}
        />
        {error && (
          <p className="text-sm text-[var(--error)] mt-2" role="alert">
            {error}
          </p>
        )}
      </Card>
    );
  }

  return (
    <>
      <Card
        elevation="base"
        padding="md"
        hoverable
        className={`transition-opacity duration-200 group ${
          isPending ? "opacity-60" : "opacity-100"
        }`}
      >
        <div className="flex items-center gap-3">
          {/* Checkbox with animated checkmark */}
          <motion.div className="relative flex-shrink-0">
            <input
              type="checkbox"
              checked={task.completed}
              onChange={handleCheckboxChange}
              disabled={isPending}
              className="h-5 w-5 min-h-[44px] min-w-[44px] md:min-h-[20px] md:min-w-[20px] rounded border-2 border-[var(--border)] text-[var(--primary)] focus:ring-2 focus:ring-[var(--ring)] cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed transition-all"
              aria-label={`Mark "${task.title}" as ${
                task.completed ? "incomplete" : "complete"
              }`}
            />
            {task.completed && (
              <motion.svg
                className="absolute inset-0 w-5 h-5 text-[var(--primary)] pointer-events-none"
                viewBox="0 0 20 20"
                fill="none"
                initial={{ pathLength: 0, opacity: 0 }}
                animate={{ pathLength: 1, opacity: 1 }}
                transition={{
                  duration: prefersReducedMotion ? 0 : 0.3,
                  ease: "easeOut"
                }}
                aria-hidden="true"
              >
                <motion.path
                  d="M6 10l2 2 6-6"
                  stroke="currentColor"
                  strokeWidth={2}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </motion.svg>
            )}
          </motion.div>

          {/* Task Details with completion animation */}
          <motion.div
            className="flex-1 min-w-0"
            animate={{
              opacity: task.completed ? 0.6 : 1,
            }}
            transition={{
              duration: prefersReducedMotion ? 0 : 0.2,
            }}
          >
            <div className="flex items-center gap-2">
              <motion.p
                className={`text-base ${
                  task.completed
                    ? "text-[var(--muted-foreground)]"
                    : "text-[var(--foreground)]"
                }`}
                animate={{
                  textDecoration: task.completed ? "line-through" : "none",
                }}
                transition={{
                  duration: prefersReducedMotion ? 0 : 0.2,
                }}
              >
                {task.title}
              </motion.p>
              {isPending && (
                <motion.div
                  className="inline-block h-4 w-4 rounded-full border-2 border-solid border-[var(--primary)] border-t-transparent"
                  role="status"
                  aria-label="Saving changes"
                  animate={
                    prefersReducedMotion ? {} : { rotate: 360 }
                  }
                  transition={
                    prefersReducedMotion
                      ? {}
                      : {
                          duration: 1,
                          repeat: Infinity,
                          ease: "linear",
                        }
                  }
                >
                  <span className="sr-only">Saving...</span>
                </motion.div>
              )}
            </div>
            {task.completed && (
              <motion.p
                className="text-xs text-[var(--success)] mt-1 flex items-center gap-1"
                initial={{ opacity: 0, y: -5 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{
                  duration: prefersReducedMotion ? 0 : 0.2,
                  delay: prefersReducedMotion ? 0 : 0.1,
                }}
              >
                <svg
                  className="w-3 h-3"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                  aria-hidden="true"
                >
                  <path
                    fillRule="evenodd"
                    d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z"
                    clipRule="evenodd"
                  />
                </svg>
                <span>Completed</span>
              </motion.p>
            )}
            {error && (
              <motion.p
                className="text-sm text-[var(--error)] mt-2"
                role="alert"
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ duration: prefersReducedMotion ? 0 : 0.2 }}
              >
                {error}
              </motion.p>
            )}
          </motion.div>

          {/* Action Buttons - Show on hover (desktop) or always (mobile) */}
          <motion.div
            className="flex gap-2 flex-shrink-0 md:opacity-0 md:group-hover:opacity-100 transition-opacity duration-200"
            initial={{ opacity: 1 }}
          >
            <Button
              variant="ghost"
              size="sm"
              onClick={() => setIsEditing(true)}
              disabled={isPending}
              aria-label={`Edit task: ${task.title}`}
            >
              Edit
            </Button>
            <Button
              variant="ghost"
              size="sm"
              onClick={handleDeleteClick}
              disabled={isPending}
              className="text-[var(--error)] hover:text-[var(--error)] hover:bg-[var(--error)]/10"
              aria-label={`Delete task: ${task.title}`}
            >
              Delete
            </Button>
          </motion.div>
        </div>
      </Card>

      {showDeleteConfirm && (
        <TaskDeleteConfirm
          taskTitle={task.title}
          isDeleting={isDeleting}
          onConfirm={handleConfirmDelete}
          onCancel={handleCancelDelete}
        />
      )}
    </>
  );
}
