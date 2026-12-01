import { formatAmount } from "../formatAmount.js";

export default function TotalRow({ label, amount, net = false }) {
  return (
    <tr className={net ? "total net" : "total"}>
      <th scope="row">{label}</th>
      <td>{formatAmount(amount)}</td>
    </tr>
  );
}
