"use client";

import React from "react";
import { Modal } from "../ui/modal";
import { Button } from "../ui/Button";

interface TaskDeleteConfirmProps {
  taskTitle: string;
  isDeleting: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}

/**
 * Enhanced TaskDeleteConfirm dialog component with Modal animations
 *
 * Features:
 * - Uses Modal component with smooth animations
 * - Upgraded Button components with design system tokens
 * - Focus trap and keyboard navigation (Escape to cancel)
 * - Warning icon with semantic colors
 * - Clear visual hierarchy
 * - Accessible to screen readers
 *
 * Modal dialog for confirming task deletion to prevent accidental deletion
 */
export function TaskDeleteConfirm({
  taskTitle,
  isDeleting,
  onConfirm,
  onCancel,
}: TaskDeleteConfirmProps) {
  return (
    <Modal
      isOpen={true}
      onClose={onCancel}
      title="Delete Task"
      size="sm"
      showCloseButton={false}
    >
      <div className="space-y-4">
        {/* Warning Icon and Message */}
        <div className="flex items-start gap-4">
          <div className="flex-shrink-0">
            <div className="flex items-center justify-center w-12 h-12 rounded-full bg-destructive/10">
              <svg
                className="w-6 h-6 text-destructive"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
                aria-hidden="true"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
                />
              </svg>
            </div>
          </div>
          <div className="flex-1 pt-1">
            <p className="text-sm text-foreground mb-3">
              Are you sure you want to delete this task?
            </p>
            <div className="bg-muted p-3 rounded-lg border border-border">
              <p className="text-sm font-medium text-foreground break-words">
                {taskTitle}
              </p>
            </div>
            <p className="text-xs text-muted-foreground mt-3">
              This action cannot be undone.
            </p>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex gap-3 justify-end pt-2">
          <Button
            type="button"
            variant="secondary"
            size="md"
            onClick={onCancel}
            disabled={isDeleting}
          >
            Cancel
          </Button>
          <Button
            type="button"
            variant="destructive"
            size="md"
            onClick={onConfirm}
            loading={isDeleting}
            disabled={isDeleting}
          >
            Delete
          </Button>
        </div>
      </div>
    </Modal>
  );
}
