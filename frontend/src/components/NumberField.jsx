import React, { useEffect, useState } from 'react';

const parse = (text) => (text === '' ? null : Number(text));

// Number input that only passes on valid values, so half-typed numbers are never saved
export default function NumberField({ value, onCommit, min = 0, max, integer = false, ...props }) {
  const [text, setText] = useState(String(value ?? ''));

  useEffect(() => {
    if (parse(text) !== (value ?? null)) setText(String(value ?? ''));
  }, [value]);

  const handleChange = (e) => {
    setText(e.target.value);
    const number = parse(e.target.value);
    if (number === null) onCommit(null);
    else if (number >= min && number <= max && (!integer || Number.isInteger(number))) onCommit(number);
  };

  return (
    <input
      type="number"
      inputMode={integer ? 'numeric' : 'decimal'}
      min={min}
      max={max}
      value={text}
      onChange={handleChange}
      onFocus={(e) => e.target.select()}
      onBlur={() => setText(String(value ?? ''))}
      {...props}
    />
  );
}
