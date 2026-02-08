"use client";

import React from "react";
import { Task } from "@/types/task";
import { TaskItem } from "./TaskItem";
import { EmptyState } from "../layout/EmptyState";
import { motion, AnimatePresence } from "framer-motion";
import { useReducedMotion } from "@/hooks/useReducedMotion";

interface TaskListProps {
  tasks: Task[];
  onToggleCompletion: (taskId: string, completed: boolean) => void;
  onUpdate: (taskId: string, title: string, completed: boolean) => Promise<void>;
  onDelete: (taskId: string) => Promise<void>;
  pendingOps?: Set<string>;
}

/**
 * Enhanced TaskList component with stagger animations
 *
 * Features:
 * - Stagger animation for list items on mount (50ms delay between items)
 * - Layout animation for adding new tasks with AnimatePresence
 * - Exit animation for deleting tasks
 * - Respects prefers-reduced-motion for accessibility
 *
 * Shows EmptyState when tasks array is empty
 * Passes update and delete handlers to TaskItem components
 */
export function TaskList({ tasks, onToggleCompletion, onUpdate, onDelete, pendingOps = new Set() }: TaskListProps) {
  const shouldReduceMotion = useReducedMotion();

  if (tasks.length === 0) {
    return (
      <EmptyState
        message="No tasks yet. Add your first task!"
        icon={
          <svg
            className="w-16 h-16"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={1.5}
              d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"
            />
          </svg>
        }
      />
    );
  }

  // Animation variants for list container
  const listVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: shouldReduceMotion ? 0 : 0.05, // 50ms delay between items
      },
    },
  };

  // Animation variants for individual items
  const itemVariants = {
    hidden: { opacity: 0, y: shouldReduceMotion ? 0 : -10 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        duration: shouldReduceMotion ? 0 : 0.2,
      }
    },
    exit: {
      opacity: 0,
      x: shouldReduceMotion ? 0 : -100,
      transition: {
        duration: shouldReduceMotion ? 0 : 0.2,
      }
    },
  };

  return (
    <motion.div
      className="space-y-3"
      variants={listVariants}
      initial="hidden"
      animate="visible"
    >
      <AnimatePresence mode="popLayout">
        {tasks.map((task) => (
          <motion.div
            key={task.id}
            variants={itemVariants}
            initial="hidden"
            animate="visible"
            exit="exit"
            layout={!shouldReduceMotion}
          >
            <TaskItem
              task={task}
              onToggleCompletion={onToggleCompletion}
              onUpdate={onUpdate}
              onDelete={onDelete}
              isPending={pendingOps.has(task.id)}
            />
          </motion.div>
        ))}
      </AnimatePresence>
    </motion.div>
  );
}
