import { formatAmount } from "../formatAmount.js";

export default function AccountSection({ title, section }) {
  return (
    <>
      <tr className="section-heading">
        <th scope="colgroup">{title}</th>
        <td />
      </tr>
      {section.accounts.map((account) => (
        <tr key={account.number} className="account">
          <th scope="row">{account.name}</th>
          <td>{formatAmount(account.amount)}</td>
        </tr>
      ))}
      <tr className="subtotal">
        <th scope="row">Total {title.toLowerCase()}</th>
        <td>{formatAmount(section.total)}</td>
      </tr>
    </>
  );
}
