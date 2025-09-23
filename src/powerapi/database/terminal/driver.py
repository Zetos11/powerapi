# Copyright (c) 2025, Inria
# Copyright (c) 2025, University of Lille
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# * Redistributions of source code must retain the above copyright notice, this
#   list of conditions and the following disclaimer.
#
# * Redistributions in binary form must reproduce the above copyright notice,
#   this list of conditions and the following disclaimer in the documentation
#   and/or other materials provided with the distribution.
#
# * Neither the name of the copyright holder nor the names of its
#   contributors may be used to endorse or promote products derived from
#   this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
# FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
# DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
# SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
# OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
from abc import ABC
from typing import Iterable

from powerapi.database.exceptions import WriteFailed
from powerapi.database.driver import WritableDatabase
from report import power_report


class TerminalOutput(WritableDatabase, ABC):
    """
    Terminal output database driver.
    Allow to show reports in terminal.
    """
    def write(self, reports: Iterable[power_report]) -> None:
        """
        Write a summary of the reports in the console.
        :param reports: Iterable of reports
        :raise: WriteFailed if the operation fails
        """
        option = 'complete'
        data_power = {}
        data_time = {}

        if option == 'complete':
            try:
                for report in reports:
                    if not report.target in data_power and not report.metadata.get('ratio') == 1.0:
                        data_power[report.target] = []
                        data_time[report.target] = []
                    if not report.metadata.get('ratio') == 1.0:
                        data_power[report.target].append(report.power)
                        data_time[report.target].append(report.timestamp)

                print(f'Power estimation ranking per target')
                print('----------------------------------')
                print('Ranking   Target            Avg Power (W)        Time Span (s)')

                for target in data_power:
                    data_power[target] = sum(data_power[target]) / len(data_power[target])
                    data_time[target] = (max(data_time[target]) - min(data_time[target])).total_seconds()

                data_order = {k: v for k, v in sorted(data_power.items(), key=lambda item: item[1], reverse=True)}

                rank = 1
                for target in data_order:
                    print(f'{rank}   {target}            {data_order[target]}        {data_time[target]}')
                    rank += 1

            except OSError as exn:
                raise WriteFailed(f'Failed to write reports to the console: {exn}') from exn

        else:
            try:
                for report in reports:
                    if not report.target in data_power and not report.metadata.get('ratio') == 1.0:
                        data_power[report.target] = []
                    if not report.metadata.get('ratio') == 1.0:
                        data_power[report.target].append(report.power)

                print(f'Ranking of the five most power hungry targets')
                print('----------------------------------')
                print('Ranking   Target            Avg Power (W)')

                for target in data_power:
                    data_power[target] = sum(data_power[target]) / len(data_power[target])

                data_order = {k: v for k, v in sorted(data_power.items(), key=lambda item: item[1], reverse=True)}

                rank = 1
                for target in data_order:
                    if not rank <= 5:
                        break
                    print(f'{rank}   {target}            {data_order[target]}')
                    rank += 1


            except OSError as exn:
                raise WriteFailed(f'Failed to write reports to the console: {exn}') from exn