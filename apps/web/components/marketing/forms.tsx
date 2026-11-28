'use client';

import Link from 'next/link';
import { useState } from 'react';

import { Button } from '@/components/ui/button';
import { FieldHint, Input, Label, Select, Textarea } from '@/components/ui/form-controls';

type FieldErrors = Record<string, string>;

function validate(values: Record<string, string>, required: string[]): FieldErrors {
  const errors: FieldErrors = {};
  required.forEach((field) => {
    if (!values[field]?.trim()) errors[field] = 'This field is required.';
  });
  if (values.email && !/^\S+@\S+\.\S+$/.test(values.email))
    errors.email = 'Enter a valid work email address.';
  return errors;
}

export function ContactForm() {
  const [errors, setErrors] = useState<FieldErrors>({});
  const [notice, setNotice] = useState('');
  function submit(formData: FormData) {
    const values = Object.fromEntries(formData.entries()) as Record<string, string>;
    const nextErrors = validate(values, ['name', 'email', 'organization', 'message']);
    setErrors(nextErrors);
    setNotice(
      Object.keys(nextErrors).length
        ? 'Review the highlighted fields before submitting.'
        : 'Contact delivery is not configured in this preview. Your message has not been sent.',
    );
  }
  return (
    <form action={submit} className="space-y-5" noValidate>
      <div className="grid gap-5 sm:grid-cols-2">
        <div>
          <Label htmlFor="name">Name</Label>
          <Input
            aria-describedby={errors.name ? 'name-error' : undefined}
            aria-invalid={Boolean(errors.name)}
            id="name"
            name="name"
          />
          {errors.name ? <FieldHint error>{errors.name}</FieldHint> : null}
        </div>
        <div>
          <Label htmlFor="email">Work email</Label>
          <Input
            aria-describedby={errors.email ? 'email-error' : undefined}
            aria-invalid={Boolean(errors.email)}
            id="email"
            name="email"
            type="email"
          />
          {errors.email ? <FieldHint error>{errors.email}</FieldHint> : null}
        </div>
      </div>
      <div>
        <Label htmlFor="organization">Organization</Label>
        <Input aria-invalid={Boolean(errors.organization)} id="organization" name="organization" />
        {errors.organization ? <FieldHint error>{errors.organization}</FieldHint> : null}
      </div>
      <div>
        <Label htmlFor="role">Your role</Label>
        <Select id="role" name="role">
          <option>Project owner</option>
          <option>Architect or consultant</option>
          <option>PMC or engineer</option>
          <option>Contractor</option>
          <option>Government authority</option>
          <option>Other</option>
        </Select>
      </div>
      <div>
        <Label htmlFor="message">What would you like to govern?</Label>
        <Textarea aria-invalid={Boolean(errors.message)} id="message" name="message" />
        {errors.message ? <FieldHint error>{errors.message}</FieldHint> : null}
      </div>
      {notice ? (
        <p aria-live="polite" className="text-sm text-muted-foreground">
          {notice}
        </p>
      ) : null}
      <Button type="submit">Validate enquiry</Button>
      <p className="text-xs text-muted-foreground">
        This public preview validates form fields only; enquiry delivery will be enabled with the
        production contact workflow.
      </p>
    </form>
  );
}

export function AccessForm({ mode }: { mode: 'login' | 'register' }) {
  const [errors, setErrors] = useState<FieldErrors>({});
  const [notice, setNotice] = useState('');
  const isRegister = mode === 'register';
  function submit(formData: FormData) {
    const values = Object.fromEntries(formData.entries()) as Record<string, string>;
    const nextErrors = validate(values, isRegister ? ['name', 'email', 'organization'] : ['email']);
    setErrors(nextErrors);
    setNotice(
      Object.keys(nextErrors).length
        ? 'Review the highlighted fields before continuing.'
        : 'Authentication is not connected in this frontend preview.',
    );
  }
  return (
    <form action={submit} className="space-y-5" noValidate>
      {isRegister ? (
        <>
          <div>
            <Label htmlFor="name">Full name</Label>
            <Input aria-invalid={Boolean(errors.name)} id="name" name="name" autoComplete="name" />
            {errors.name ? <FieldHint error>{errors.name}</FieldHint> : null}
          </div>
          <div>
            <Label htmlFor="organization">Organization</Label>
            <Input
              aria-invalid={Boolean(errors.organization)}
              id="organization"
              name="organization"
              autoComplete="organization"
            />
            {errors.organization ? <FieldHint error>{errors.organization}</FieldHint> : null}
          </div>
        </>
      ) : null}
      <div>
        <Label htmlFor="email">Work email</Label>
        <Input
          aria-invalid={Boolean(errors.email)}
          autoComplete="email"
          id="email"
          name="email"
          type="email"
        />
        {errors.email ? <FieldHint error>{errors.email}</FieldHint> : null}
      </div>
      {notice ? (
        <p aria-live="polite" className="text-sm text-muted-foreground">
          {notice}
        </p>
      ) : null}
      <Button className="w-full" type="submit">
        {isRegister ? 'Validate access request' : 'Continue securely'}
      </Button>
      <p className="text-center text-xs text-muted-foreground">
        {isRegister ? (
          <>
            Already invited?{' '}
            <Link className="text-blue-700 underline" href="/login">
              Log in
            </Link>
          </>
        ) : (
          <>
            Need access?{' '}
            <Link className="text-blue-700 underline" href="/register">
              Request an invitation
            </Link>
          </>
        )}
      </p>
    </form>
  );
}
